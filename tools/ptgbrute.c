/* ptgbrute - Path to Greatness segment sweeper, AES-NI, OpenMP.
 *
 * Each segment is one AES-256-CBC block whose key is the two answers
 * concatenated to exactly 32 bytes; a key is right when the decrypted block's
 * last eight bytes are PKCS#7 0x08 (false positive 2^-64).
 *
 * Because the block is single, CBC is AES_dec(ct) XOR iv, so the test is
 *     high64(AES256_dec(key, ct)) == high64(iv) ^ 0x0808080808080808
 *
 * Candidate sides are given either as a plain list file (one per line) or as a
 * product of up to four list files, whose words are concatenated; only
 * combinations whose total length is the side's exact width are generated, so
 * a multi-word phrase space costs no disk.
 *
 * Build:
 *   gcc -O3 -maes -msse4.1 -mavx -fopenmp -o tools/ptgbrute.exe tools/ptgbrute.c
 *
 * Certify before trusting a zero:
 *   tools/ptgbrute.exe --seg 2 --left L.txt --right R.txt --witness <l> <r>
 * replaces the ciphertext with one encrypted under that pair and re-runs the
 * identical path; it must report exactly that hit.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <wmmintrin.h>
#include <smmintrin.h>
#ifdef _OPENMP
#include <omp.h>
#endif

/* ------------------------------------------------------------- the segments */
struct Seg { const char *ct_b64; const char *iv; int left_len, right_len; int left_clue; };
static const struct Seg SEGS[5] = {
    {0, 0, 0, 0, 0},
    {"I2c6TXU/Z1oCKnEQTWZUvg==", "few_n_far_btween", 16, 16, 1},
    {"RWaBo4ChEOM/i+MLy2NUpg==", "nocturnal_sugars", 12, 20, 4},
    {"16GmtUINaYuN7f1RlBO5sQ==", "colors_on_leaves",  8, 24, 3},
    {"7CZlZjwCMGUb/TZm07b9dg==", "seconds_of_dream", 15, 17, 2},
};

static int b64val(char c) {
    if (c >= 'A' && c <= 'Z') return c - 'A';
    if (c >= 'a' && c <= 'z') return c - 'a' + 26;
    if (c >= '0' && c <= '9') return c - '0' + 52;
    if (c == '+') return 62;
    if (c == '/') return 63;
    return -1;
}
static void b64dec16(const char *s, unsigned char *out) {
    int acc = 0, bits = 0, n = 0;
    for (; *s; s++) {
        int v = b64val(*s);
        if (v < 0) continue;
        acc = (acc << 6) | v; bits += 6;
        if (bits >= 8) { bits -= 8; if (n < 16) out[n++] = (acc >> bits) & 0xff; }
    }
}

/* ------------------------------------------------------------ AES-256, AES-NI */
#define KEYEXP1(k, g) key_exp(k, _mm_shuffle_epi32(g, 0xff))
#define KEYEXP2(k, g) key_exp(k, _mm_shuffle_epi32(g, 0xaa))
static inline __m128i key_exp(__m128i key, __m128i g) {
    key = _mm_xor_si128(key, _mm_slli_si128(key, 4));
    key = _mm_xor_si128(key, _mm_slli_si128(key, 4));
    key = _mm_xor_si128(key, _mm_slli_si128(key, 4));
    return _mm_xor_si128(key, g);
}

/* high 64 bits of AES-256 decrypt of ct under this 32-byte key */
static inline uint64_t dec_hi64(const unsigned char *key, __m128i ct) {
    __m128i k0 = _mm_loadu_si128((const __m128i *)key);
    __m128i k1 = _mm_loadu_si128((const __m128i *)(key + 16));
    __m128i rk[15];
    rk[0] = k0; rk[1] = k1;
    rk[2]  = KEYEXP1(rk[0],  _mm_aeskeygenassist_si128(rk[1],  0x01));
    rk[3]  = KEYEXP2(rk[1],  _mm_aeskeygenassist_si128(rk[2],  0x00));
    rk[4]  = KEYEXP1(rk[2],  _mm_aeskeygenassist_si128(rk[3],  0x02));
    rk[5]  = KEYEXP2(rk[3],  _mm_aeskeygenassist_si128(rk[4],  0x00));
    rk[6]  = KEYEXP1(rk[4],  _mm_aeskeygenassist_si128(rk[5],  0x04));
    rk[7]  = KEYEXP2(rk[5],  _mm_aeskeygenassist_si128(rk[6],  0x00));
    rk[8]  = KEYEXP1(rk[6],  _mm_aeskeygenassist_si128(rk[7],  0x08));
    rk[9]  = KEYEXP2(rk[7],  _mm_aeskeygenassist_si128(rk[8],  0x00));
    rk[10] = KEYEXP1(rk[8],  _mm_aeskeygenassist_si128(rk[9],  0x10));
    rk[11] = KEYEXP2(rk[9],  _mm_aeskeygenassist_si128(rk[10], 0x00));
    rk[12] = KEYEXP1(rk[10], _mm_aeskeygenassist_si128(rk[11], 0x20));
    rk[13] = KEYEXP2(rk[11], _mm_aeskeygenassist_si128(rk[12], 0x00));
    rk[14] = KEYEXP1(rk[12], _mm_aeskeygenassist_si128(rk[13], 0x40));
    __m128i m = _mm_xor_si128(ct, rk[14]);
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[13]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[12]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[11]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[10]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[9]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[8]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[7]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[6]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[5]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[4]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[3]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[2]));
    m = _mm_aesdec_si128(m, _mm_aesimc_si128(rk[1]));
    m = _mm_aesdeclast_si128(m, rk[0]);
    return (uint64_t)_mm_extract_epi64(m, 1);
}

/* full AES-256-CBC encrypt of one block, for the witness mode */
static void enc_block(const unsigned char *key, const unsigned char *iv,
                      const unsigned char *pt, unsigned char *out) {
    __m128i rk[15];
    rk[0] = _mm_loadu_si128((const __m128i *)key);
    rk[1] = _mm_loadu_si128((const __m128i *)(key + 16));
    rk[2]  = KEYEXP1(rk[0],  _mm_aeskeygenassist_si128(rk[1],  0x01));
    rk[3]  = KEYEXP2(rk[1],  _mm_aeskeygenassist_si128(rk[2],  0x00));
    rk[4]  = KEYEXP1(rk[2],  _mm_aeskeygenassist_si128(rk[3],  0x02));
    rk[5]  = KEYEXP2(rk[3],  _mm_aeskeygenassist_si128(rk[4],  0x00));
    rk[6]  = KEYEXP1(rk[4],  _mm_aeskeygenassist_si128(rk[5],  0x04));
    rk[7]  = KEYEXP2(rk[5],  _mm_aeskeygenassist_si128(rk[6],  0x00));
    rk[8]  = KEYEXP1(rk[6],  _mm_aeskeygenassist_si128(rk[7],  0x08));
    rk[9]  = KEYEXP2(rk[7],  _mm_aeskeygenassist_si128(rk[8],  0x00));
    rk[10] = KEYEXP1(rk[8],  _mm_aeskeygenassist_si128(rk[9],  0x10));
    rk[11] = KEYEXP2(rk[9],  _mm_aeskeygenassist_si128(rk[10], 0x00));
    rk[12] = KEYEXP1(rk[10], _mm_aeskeygenassist_si128(rk[11], 0x20));
    rk[13] = KEYEXP2(rk[11], _mm_aeskeygenassist_si128(rk[12], 0x00));
    rk[14] = KEYEXP1(rk[12], _mm_aeskeygenassist_si128(rk[13], 0x40));
    __m128i m = _mm_xor_si128(_mm_loadu_si128((const __m128i *)pt),
                              _mm_loadu_si128((const __m128i *)iv));
    m = _mm_xor_si128(m, rk[0]);
    for (int i = 1; i <= 13; i++) m = _mm_aesenc_si128(m, rk[i]);
    m = _mm_aesenclast_si128(m, rk[14]);
    _mm_storeu_si128((__m128i *)out, m);
}

/* ------------------------------------------------------------------- lists */
typedef struct {
    char *buf;
    char **w;          /* words, sorted by length */
    int  *len;
    long  n;
    int   maxlen;
    long *start;       /* start[l], count[l] by length */
    long *count;
} List;

static int cmp_bylen(const void *a, const void *b) {
    const char *x = *(const char *const *)a, *y = *(const char *const *)b;
    size_t lx = strlen(x), ly = strlen(y);
    if (lx != ly) return lx < ly ? -1 : 1;
    return strcmp(x, y);
}

static void load_list(const char *path, List *L, int cap) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
    fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
    L->buf = (char *)malloc(sz + 2);
    if (fread(L->buf, 1, sz, f) != (size_t)sz) { fprintf(stderr, "read %s\n", path); exit(2); }
    fclose(f);
    L->buf[sz] = 0;
    long cnt = 0;
    for (long i = 0; i < sz; i++) if (L->buf[i] == '\n') cnt++;
    cnt += 2;
    L->w = (char **)malloc(sizeof(char *) * cnt);
    L->n = 0;
    char *p = L->buf;
    while (*p) {
        char *q = p;
        while (*q && *q != '\n' && *q != '\r') q++;
        char save = *q;
        *q = 0;
        int l = (int)strlen(p);
        if (l > 0 && l <= cap) L->w[L->n++] = p;
        p = q + (save ? 1 : 0);
        while (*p == '\n' || *p == '\r') p++;
    }
    qsort(L->w, L->n, sizeof(char *), cmp_bylen);
    L->maxlen = cap;
    L->len = (int *)malloc(sizeof(int) * (L->n ? L->n : 1));
    L->start = (long *)calloc(cap + 2, sizeof(long));
    L->count = (long *)calloc(cap + 2, sizeof(long));
    for (long i = 0; i < L->n; i++) {
        L->len[i] = (int)strlen(L->w[i]);
        if (L->count[L->len[i]] == 0) L->start[L->len[i]] = i;
        L->count[L->len[i]]++;
    }
}

/* a side: product of nl lists, total length exactly want */
typedef struct { List L[4]; int nl; int want; } Side;

/* all length compositions of want over the side's lists */
typedef struct { int l[4]; } Comp;
static Comp *comps(const Side *s, long *out_n) {
    Comp *c = NULL; long n = 0, cap = 0;
    int l[4];
    int m0 = s->nl > 0 ? s->L[0].maxlen : 0;
    for (l[0] = 1; l[0] <= (s->nl >= 1 ? m0 : 1); l[0]++) {
        if (s->nl == 1) {
            if (l[0] != s->want || s->L[0].count[l[0]] == 0) continue;
            if (n == cap) { cap = cap ? cap * 2 : 64; c = (Comp *)realloc(c, cap * sizeof(Comp)); }
            c[n].l[0] = l[0]; n++;
            continue;
        }
        if (s->L[0].count[l[0]] == 0) continue;
        for (l[1] = 1; l[1] <= s->L[1].maxlen; l[1]++) {
            if (s->L[1].count[l[1]] == 0) continue;
            if (s->nl == 2) {
                if (l[0] + l[1] != s->want) continue;
                if (n == cap) { cap = cap ? cap * 2 : 64; c = (Comp *)realloc(c, cap * sizeof(Comp)); }
                c[n].l[0] = l[0]; c[n].l[1] = l[1]; n++;
                continue;
            }
            for (l[2] = 1; l[2] <= s->L[2].maxlen; l[2]++) {
                if (s->L[2].count[l[2]] == 0) continue;
                if (s->nl == 3) {
                    if (l[0] + l[1] + l[2] != s->want) continue;
                    if (n == cap) { cap = cap ? cap * 2 : 64; c = (Comp *)realloc(c, cap * sizeof(Comp)); }
                    c[n].l[0] = l[0]; c[n].l[1] = l[1]; c[n].l[2] = l[2]; n++;
                    continue;
                }
                for (l[3] = 1; l[3] <= s->L[3].maxlen; l[3]++) {
                    if (s->L[3].count[l[3]] == 0) continue;
                    if (l[0] + l[1] + l[2] + l[3] != s->want) continue;
                    if (n == cap) { cap = cap ? cap * 2 : 64; c = (Comp *)realloc(c, cap * sizeof(Comp)); }
                    c[n].l[0] = l[0]; c[n].l[1] = l[1];
                    c[n].l[2] = l[2]; c[n].l[3] = l[3]; n++;
                }
            }
        }
    }
    *out_n = n;
    return c;
}

/* materialise one side into a flat buffer of fixed-width strings */
static char *materialise(const Side *s, long *out_n) {
    long nc = 0;
    Comp *c = comps(s, &nc);
    long total = 0;
    for (long i = 0; i < nc; i++) {
        long t = 1;
        for (int k = 0; k < s->nl; k++) t *= s->L[k].count[c[i].l[k]];
        total += t;
    }
    char *buf = (char *)malloc((size_t)total * s->want);
    if (!buf) { fprintf(stderr, "out of memory for %ld strings\n", total); exit(2); }
    long w = 0;
    for (long i = 0; i < nc; i++) {
        const List *A = &s->L[0];
        long as = A->start[c[i].l[0]], an = A->count[c[i].l[0]];
        for (long a = 0; a < an; a++) {
            if (s->nl == 1) {
                memcpy(buf + (size_t)w * s->want, A->w[as + a], s->want); w++;
                continue;
            }
            const List *B = &s->L[1];
            long bs = B->start[c[i].l[1]], bn = B->count[c[i].l[1]];
            for (long b = 0; b < bn; b++) {
                if (s->nl == 2) {
                    char *d = buf + (size_t)w * s->want;
                    memcpy(d, A->w[as + a], c[i].l[0]);
                    memcpy(d + c[i].l[0], B->w[bs + b], c[i].l[1]);
                    w++; continue;
                }
                const List *C = &s->L[2];
                long cs = C->start[c[i].l[2]], cn = C->count[c[i].l[2]];
                for (long cc = 0; cc < cn; cc++) {
                    if (s->nl == 3) {
                        char *d = buf + (size_t)w * s->want;
                        memcpy(d, A->w[as + a], c[i].l[0]);
                        memcpy(d + c[i].l[0], B->w[bs + b], c[i].l[1]);
                        memcpy(d + c[i].l[0] + c[i].l[1], C->w[cs + cc], c[i].l[2]);
                        w++; continue;
                    }
                    const List *D = &s->L[3];
                    long ds = D->start[c[i].l[3]], dn = D->count[c[i].l[3]];
                    for (long d2 = 0; d2 < dn; d2++) {
                        char *d = buf + (size_t)w * s->want;
                        int o = 0;
                        memcpy(d + o, A->w[as + a], c[i].l[0]); o += c[i].l[0];
                        memcpy(d + o, B->w[bs + b], c[i].l[1]); o += c[i].l[1];
                        memcpy(d + o, C->w[cs + cc], c[i].l[2]); o += c[i].l[2];
                        memcpy(d + o, D->w[ds + d2], c[i].l[3]);
                        w++;
                    }
                }
            }
        }
    }
    free(c);
    *out_n = w;
    return buf;
}

int main(int argc, char **argv) {
    int seg = 0, nwit = 0;
    const char *wit_l = 0, *wit_r = 0;
    Side left = {{{0}}, 0, 0}, right = {{{0}}, 0, 0};
    const char *lp[4] = {0}, *rp[4] = {0};
    int nlp = 0, nrp = 0;
    int threads = 0;
    long progress_every = 0;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--seg")) seg = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--left")) lp[nlp++] = argv[++i];
        else if (!strcmp(argv[i], "--right")) rp[nrp++] = argv[++i];
        else if (!strcmp(argv[i], "--threads")) threads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--witness")) { wit_l = argv[++i]; wit_r = argv[++i]; nwit = 1; }
        else if (!strcmp(argv[i], "--progress")) progress_every = atol(argv[++i]);
        else { fprintf(stderr, "unknown arg %s\n", argv[i]); return 2; }
    }
    if (seg < 1 || seg > 4 || !nlp || !nrp) {
        fprintf(stderr,
            "usage: ptgbrute --seg N --left f [--left f2 ...] --right f [--right f2 ...]\n"
            "                [--witness LEFT RIGHT] [--threads T] [--progress N]\n"
            "  repeated --left/--right files are concatenated as a word product\n");
        return 2;
    }
    const struct Seg *S = &SEGS[seg];
    left.nl = nlp; left.want = S->left_len;
    right.nl = nrp; right.want = S->right_len;
    for (int i = 0; i < nlp; i++) load_list(lp[i], &left.L[i], S->left_len);
    for (int i = 0; i < nrp; i++) load_list(rp[i], &right.L[i], S->right_len);

    unsigned char ct[16], iv[16];
    b64dec16(S->ct_b64, ct);
    memcpy(iv, S->iv, 16);

    if (nwit) {
        if ((int)strlen(wit_l) != S->left_len || (int)strlen(wit_r) != S->right_len) {
            fprintf(stderr, "witness lengths must be %d and %d\n", S->left_len, S->right_len);
            return 2;
        }
        unsigned char key[32], pt[16];
        memcpy(key, wit_l, S->left_len);
        memcpy(key + S->left_len, wit_r, S->right_len);
        memcpy(pt, "WITNESS!", 8);
        memset(pt + 8, 8, 8);
        enc_block(key, iv, pt, ct);
        fprintf(stderr, "[witness mode] ciphertext replaced; expecting the hit %s|%s\n",
                wit_l, wit_r);
    }

    /* Whichever side has fewer candidates is materialised; the other is
     * streamed composition by composition, so a billion-string phrase space
     * costs no memory. */
    long ncL = 0, ncR = 0;
    Comp *cL = comps(&left, &ncL), *cR = comps(&right, &ncR);
    double cntL = 0, cntR = 0;
    for (long i = 0; i < ncL; i++) {
        double t = 1;
        for (int k = 0; k < left.nl; k++) t *= (double)left.L[k].count[cL[i].l[k]];
        cntL += t;
    }
    for (long i = 0; i < ncR; i++) {
        double t = 1;
        for (int k = 0; k < right.nl; k++) t *= (double)right.L[k].count[cR[i].l[k]];
        cntR += t;
    }
    fprintf(stderr, "left %.5g x right %.5g = %.5g pairs\n",
            cntL, cntR, cntL * cntR);
    if (cntL == 0 || cntR == 0) { printf("TESTED 0\nHITS 0\n"); return 1; }
    /* stream the bigger side */
    int stream_right = (cntR >= cntL);
    const Side *mat_side = stream_right ? &left : &right;
    const Side *str_side = stream_right ? &right : &left;
    Comp *cS = stream_right ? cR : cL;
    long ncS = stream_right ? ncR : ncL;
    if ((stream_right ? cntL : cntR) > 2.0e8) {
        fprintf(stderr, "materialised side too large (%.3g)\n",
                stream_right ? cntL : cntR);
        return 2;
    }
    long nM = 0;
    char *Mb = materialise(mat_side, &nM);
    const int mat_off = stream_right ? 0 : S->left_len;
    const int str_off = stream_right ? S->left_len : 0;
    const int mat_len = mat_side->want, str_len = str_side->want;

#ifdef _OPENMP
    if (threads > 0) omp_set_num_threads(threads);
#endif
    __m128i CT = _mm_loadu_si128((const __m128i *)ct);
    uint64_t target;
    memcpy(&target, iv + 8, 8);
    target ^= 0x0808080808080808ULL;

    const int LL = S->left_len, RL = S->right_len;
    long hits = 0;
    double t0 = 0, t1 = 0;
#ifdef _OPENMP
    t0 = omp_get_wtime();
#endif

#define TEST_LEFTS                                                            \
    do {                                                                      \
        for (long l = 0; l < nM; l++) {                                       \
            memcpy(key + mat_off, Mb + (size_t)l * mat_len, mat_len);         \
            if (dec_hi64(key, CT) == target) {                                \
                char ha[33], hb[33];                                          \
                memcpy(ha, key, LL); ha[LL] = 0;                              \
                memcpy(hb, key + LL, RL); hb[RL] = 0;                         \
                _Pragma("omp critical")                                       \
                printf("HIT %s | %s\n", ha, hb);                              \
                hits++;                                                       \
            }                                                                 \
        }                                                                     \
    } while (0)

    for (long ci = 0; ci < ncS; ci++) {
        const int l0 = cS[ci].l[0];
        const List *A = &str_side->L[0];
        const long as = A->start[l0], an = A->count[l0];
        const int nl = str_side->nl;
#pragma omp parallel for schedule(dynamic, 8) reduction(+:hits)
        for (long a = 0; a < an; a++) {
            unsigned char key[32];
            memcpy(key + str_off, A->w[as + a], l0);
            if (nl == 1) { TEST_LEFTS; continue; }
            const int l1 = cS[ci].l[1];
            const List *B = &str_side->L[1];
            const long bs = B->start[l1], bn = B->count[l1];
            for (long b = 0; b < bn; b++) {
                memcpy(key + str_off + l0, B->w[bs + b], l1);
                if (nl == 2) { TEST_LEFTS; continue; }
                const int l2 = cS[ci].l[2];
                const List *C = &str_side->L[2];
                const long cs = C->start[l2], cn = C->count[l2];
                for (long c2 = 0; c2 < cn; c2++) {
                    memcpy(key + str_off + l0 + l1, C->w[cs + c2], l2);
                    if (nl == 3) { TEST_LEFTS; continue; }
                    const int l3 = cS[ci].l[3];
                    const List *D = &str_side->L[3];
                    const long ds = D->start[l3], dn = D->count[l3];
                    for (long d2 = 0; d2 < dn; d2++) {
                        memcpy(key + str_off + l0 + l1 + l2, D->w[ds + d2], l3);
                        TEST_LEFTS;
                    }
                }
            }
        }
        if (progress_every) {
#ifdef _OPENMP
            t1 = omp_get_wtime();
#endif
            fprintf(stderr, "  split %ld/%ld done  %.1f s\n", ci + 1, ncS, t1 - t0);
        }
    }
#ifdef _OPENMP
    t1 = omp_get_wtime();
#endif
    double pairs = cntL * cntR;
    fprintf(stderr, "%.5g pairs in %.1f s  (%.3g keys/s)\n", pairs, t1 - t0,
            (t1 - t0) > 0 ? pairs / (t1 - t0) : 0.0);
    printf("TESTED %.0f\nHITS %ld\n", pairs, hits);
    return hits ? 0 : 1;
}
