// 3D implicit-solvent lipid membrane (Cooke, Kremer & Deserno 2005, eqs 1-4).
// One lipid = head + 2 tails. Reduced units: eps = sigma = mass = 1, friction 1.
//
// Optional physics, each off by default:
//   solutes   plain WCA beads; they have no rule about "inside" or "membrane".
//   feed      with feed > 0 fuel is a finite pool: it arrives at this rate, each lipid made
//             uses one molecule, and its activity is its concentration.
//   catalyst  with rcat > 0 the fuel reaction (both directions) runs only within rcat of a
//             solute bead: forward and reverse are sped up equally, so balance is kept.
//   reactions lipid <-> fuel and lipid <-> waste, each obeying detailed balance on its
//             own INCLUDING the interaction energy, so zf == zw is equilibrium and
//             zf != zw is the only drive.
//
//   ckpt      path of a checkpoint, rewritten after every frame; if it exists the run resumes
//             from it and cuts stdout back to the frames it covers.
//   probe     path for a diagnostic: histograms of the interaction energy dU (bins of 1) for
//             random trial insertions near catalysts (c) and anywhere (a), and for lipids present (d).
//
// usage: membrane3d key=value ...   frames go to stdout (see write()).
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <fstream>
#include <unistd.h>
#include <random>
#include <string>
#include <array>
#include <vector>
#include <algorithm>
using namespace std;
typedef vector<double> V;
static double L, wc, T, dt; static bool attract;
static const double rc = pow(2., 1. / 6);
struct Bead { double x[3], v[3], f[3]; int mol; char type; };  // type 0 head 1 tail 2 solute
static vector<Bead> b; static vector<long> born; static long nextid = 0;
static int nl = 0;  // beads 0..3*nl-1 are lipids, the rest solutes
static vector<vector<int>> nbr, oth; static vector<char> tail; static vector<double> xref; static const double skin = .7;
static inline double img(double a) { return a - L * nearbyint(a / L); }
static inline double size(char a, char c) { return (a == 1 && c == 1) ? 1. : (a == 2 || c == 2) ? 1. : .95; }
// pair energy and force/r
static inline double pairU(char a, char c, double r2, double &g) {
  g = 0; double u = 0, s = size(a, c), cut = rc * s, r = sqrt(r2); bool tt = a == 1 && c == 1 && attract;
  if (r < cut) { double z = s * s / r2; z = z * z * z; u = 4 * (z * z - z) + 1; g = 24 * z * (2 * z - 1) / r2; if (tt) u -= 1; }
  else if (tt && r < rc + wc) { double q = M_PI * (r - rc) / (2 * wc), co = cos(q); u = -co * co; g = -M_PI / (2 * wc) * sin(2 * q) / r; }
  return u;
}
static inline double bond(const double *p, const double *q, bool fene, double &g) {
  double r2 = 0; for (int k = 0; k < 3; k++) { double d = img(p[k] - q[k]); r2 += d * d; }
  if (fene) { if (r2 >= 2.25) { g = 0; return 1e9; } g = -30 / (1 - r2 / 2.25); return -.5 * 30 * 2.25 * log(1 - r2 / 2.25); }
  double r = sqrt(r2); g = -10 * (r - 4) / r; return 5 * (r - 4) * (r - 4);
}
static vector<vector<int>> cells; static int nc;
static int cellof(const double *x) { int c = 0; for (int k = 0; k < 3; k++) { double w = x[k] - L * floor(x[k] / L); c = c * nc + min(nc - 1, int(w / L * nc)); } return c; }
static void bin(double cut) { nc = max(3, int(L / cut)); cells.assign(nc * nc * nc, {}); for (int i = 0; i < (int)b.size(); i++) cells[cellof(b[i].x)].push_back(i); }
template <class F> static void around(const double *x, F fn) {
  int q[3]; for (int k = 0; k < 3; k++) { double w = x[k] - L * floor(x[k] / L); q[k] = min(nc - 1, int(w / L * nc)); }
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) for (int k = -1; k <= 1; k++)
    for (int m : cells[((q[0] + i + nc) % nc * nc + (q[1] + j + nc) % nc) * nc + (q[2] + k + nc) % nc]) fn(m);
}
static void build() {  // Verlet list from a cell-sorted copy; each pair is stored once (i < j)
  double cut = rc + wc + skin; int n = b.size(); nc = max(3, int(L / cut)); int C = nc * nc * nc;
  static vector<int> st, id, ce; static vector<float> X; static float r2[8192]; st.assign(C + 1, 0); id.resize(n); ce.resize(n); X.resize(3 * n); nbr.resize(n); oth.resize(n); tail.resize(n); xref.resize(3 * n);
  for (int i = 0; i < n; i++) { ce[i] = cellof(b[i].x); st[ce[i] + 1]++; for (int k = 0; k < 3; k++) xref[3 * i + k] = b[i].x[k]; }
  for (int c = 0; c < C; c++) st[c + 1] += st[c];
  { vector<int> w(st.begin(), st.end() - 1); for (int i = 0; i < n; i++) id[w[ce[i]]++] = i; }
  for (int q = 0; q < n; q++) tail[q] = b[id[q]].type == 1;
  float *sx = X.data(), *sy = sx + n, *sz = sy + n; for (int q = 0; q < n; q++) { const double *x = b[id[q]].x; sx[q] = x[0] - L * floor(x[0] / L); sy[q] = x[1] - L * floor(x[1] / L); sz[q] = x[2] - L * floor(x[2] / L); }
  const float Lf = L, Li = 1 / L, big = cut * cut, small = (rc + skin) * (rc + skin);
  for (int c = 0; c < C; c++) { if (st[c] == st[c + 1]) continue; int ci = c / nc / nc, cj = c / nc % nc, ck = c % nc;
    static const int H[14][3] = {{0,0,0},{0,0,1},{0,1,-1},{0,1,0},{0,1,1},{1,-1,-1},{1,-1,0},{1,-1,1},{1,0,-1},{1,0,0},{1,0,1},{1,1,-1},{1,1,0},{1,1,1}};
    bool full = nc < 3;
    for (int q = st[c]; q < st[c + 1]; q++) { int i = id[q]; bool ti = b[i].type == 1; float x = sx[q], y = sy[q], z = sz[q]; static int tt[8192], ot[8192]; int nt = 0, no = 0;
      for (int h = 0; h < 14; h++) { int d = ((ci + H[h][0] + nc) % nc * nc + (cj + H[h][1] + nc) % nc) * nc + (ck + H[h][2] + nc) % nc, s0 = h ? st[d] : q + 1, m = st[d + 1] - s0;
        const float *__restrict ax = sx + s0, *__restrict ay = sy + s0, *__restrict az = sz + s0;
        for (int a = 0; a < m; a++) { float e = x - ax[a], f = y - ay[a], g = z - az[a]; e -= Lf * rintf(e * Li); f -= Lf * rintf(f * Li); g -= Lf * rintf(g * Li); r2[a] = e * e + f * f + g * g; }
        if (ti) for (int a = 0; a < m; a++) { bool t = tail[s0 + a]; tt[nt] = id[s0 + a]; nt += t & (r2[a] < big); ot[no] = id[s0 + a]; no += !t & (r2[a] < small); }
        else for (int a = 0; a < m; a++) { ot[no] = id[s0 + a]; no += r2[a] < small; } }
      nbr[i].assign(tt, tt + nt); oth[i].assign(ot, ot + no); } (void)full; }
}
static double forces() {
  static vector<float> X, F; int n = b.size(); X.resize(3 * n); F.assign(3 * n, 0); double U = 0;
  for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) { double w = b[i].x[k]; X[3 * i + k] = w - L * floor(w / L); }
  const float Lf = L, Li = 1 / L;  static float dx[4096], dy[4096], dz[4096]; const float *Y = X.data();
  for (int i = 0; i < n; i++) { const float x = Y[3 * i], y = Y[3 * i + 1], z = Y[3 * i + 2]; float fx = 0, fy = 0, fz = 0;
    for (int pass = 0; pass < 2; pass++) { auto &list = pass ? oth[i] : nbr[i]; const int *__restrict q = list.data(); int m = list.size(); if (!m) continue;
      static float ux[4096], uy[4096], uz[4096]; const float cwc = M_PI / wc, rcf = rc, r0 = rc + wc, amp = attract ? .5 * M_PI / wc : 0, lid = attract ? 1 : 0;
      // closed form of pairU, written without branches or table gathers so it vectorises
      auto run = [&](float sg, bool tt, const int *__restrict q, int m) { float e = 0; const float s2 = sg * sg, c2 = rcf * rcf * s2;
        #pragma GCC novector
        for (int a = 0; a < m; a++) { const float *p = Y + 3 * q[a]; ux[a] = p[0]; uy[a] = p[1]; uz[a] = p[2]; }
        float ax = 0, ay = 0, az = 0; const float li = Li, lf = Lf, px = x, py = y, pz = z, k1 = cwc, k2 = rcf, k3 = r0, k4 = amp, k5 = lid;
        if (tt) {
        #pragma omp simd reduction(+:e,ax,ay,az)
        for (int a = 0; a < m; a++) { float u = px - ux[a], v = py - uy[a], w = pz - uz[a]; u -= lf * rintf(u * li); v -= lf * rintf(v * li); w -= lf * rintf(w * li); float h = u * u + v * v + w * w; h = h > .3f ? h : .3f;
          float i2 = 1 / h, k = i2 * i2 * i2, r = sqrtf(h), t = k1 * (r - k2) - 1.57079633f, t2 = t * t;  // cos t = sin(theta), sin t = -cos(theta)
          float cs = 1 + t2 * (-.5f + t2 * (.0416666418f + t2 * (-.00138884f + t2 * 2.47e-5f))), sn = t * (1 + t2 * (-.166666567f + t2 * (.00833306f + t2 * (-.000198107f + t2 * 2.6e-6f))));
          float gc = 24 * k * (2 * k - 1) * i2, ec = 4 * (k * k - k) + 1 - k5, ga = -k4 * cs / r, ea = -.5f * k5 * (1 - sn); ga = r < k3 ? ga : 0.f; ea = r < k3 ? ea : 0.f;
          float g = h < c2 ? gc : ga; e += h < c2 ? ec : ea; dx[a] = g * u; dy[a] = g * v; dz[a] = g * w; ax += g * u; ay += g * v; az += g * w; }
        } else {
        #pragma omp simd reduction(+:e,ax,ay,az)
        for (int a = 0; a < m; a++) { float u = px - ux[a], v = py - uy[a], w = pz - uz[a]; u -= lf * rintf(u * li); v -= lf * rintf(v * li); w -= lf * rintf(w * li); float h = u * u + v * v + w * w; h = h > .3f ? h : .3f;
          float i2 = 1 / h, k = s2 * i2; k = k * k * k; float g = h < c2 ? 24 * k * (2 * k - 1) * i2 : 0.f; e += h < c2 ? 4 * (k * k - k) + 1 : 0.f; dx[a] = g * u; dy[a] = g * v; dz[a] = g * w; ax += g * u; ay += g * v; az += g * w; }
        }
        fx += ax; fy += ay; fz += az;
        U += e;
        #pragma GCC novector
        for (int a = 0; a < m; a++) { float *p = F.data() + 3 * q[a]; p[0] -= dx[a]; p[1] -= dy[a]; p[2] -= dz[a]; } };
      if (!pass) run(1.f, true, q, m);
      else if (b[i].type == 2) run(1.f, false, q, m);
      else { static int A[4096], B[4096]; int na = 0, nb = 0; for (int a = 0; a < m; a++) { if (b[q[a]].type == 2) B[nb++] = q[a]; else A[na++] = q[a]; } run(.95f, false, A, na); run(1.f, false, B, nb); } }
    F[3 * i] += fx; F[3 * i + 1] += fy; F[3 * i + 2] += fz; }
  for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) b[i].f[k] = F[3 * i + k];
  for (int m = 0; m < nl; m++) for (int e = 0; e < 3; e++) { int i = 3 * m + (e == 1), j = 3 * m + (e == 0 ? 1 : 2); double g;
      double u = bond(b[i].x, b[j].x, e < 2, g); if (u > 1e8) { fprintf(stderr, "bond broke\n"); exit(3); } U += u;
      for (int k = 0; k < 3; k++) { double d = img(b[i].x[k] - b[j].x[k]); b[i].f[k] += g * d; b[j].f[k] -= g * d; } }
  return U;
}
static mt19937_64 rng; static normal_distribution<double> G; static uniform_real_distribution<double> R;
static void unit(double *u) { double s = 0; do { s = 0; for (int k = 0; k < 3; k++) { u[k] = 2 * R(rng) - 1; s += u[k] * u[k]; } } while (s > 1 || s < 1e-4); s = sqrt(s); for (int k = 0; k < 3; k++) u[k] /= s; }
static void frame(double e[3][3]) {  // random orientation
  double a[3], d, n = 0; unit(e[0]); do { unit(a); d = a[0] * e[0][0] + a[1] * e[0][1] + a[2] * e[0][2]; } while (fabs(d) > .9);
  for (int k = 0; k < 3; k++) { e[1][k] = a[k] - d * e[0][k]; n += e[1][k] * e[1][k]; } for (int k = 0; k < 3; k++) e[1][k] /= sqrt(n);
  for (int k = 0; k < 3; k++) e[2][k] = e[0][(k + 1) % 3] * e[1][(k + 2) % 3] - e[0][(k + 2) % 3] * e[1][(k + 1) % 3];
}
// interaction energy of a lipid (non-bonded with everything else, skipping molecule `skip`)
static double external(const double x[3][3], int skip) {
  double U = 0; for (int a = 0; a < 3; a++) around(x[a], [&](int j) { if (skip >= 0 && j / 3 == skip && j < 3 * nl) return;
      double r2 = 0; for (int k = 0; k < 3; k++) { double d = img(x[a][k] - b[j].x[k]); r2 += d * d; } if (r2 < (rc + wc) * (rc + wc)) { double g; U += pairU(a > 0, b[j].type, r2, g); } });
  return U;
}
static void put(const double x[3][3], const double v[3][3]) {
  Bead q[3]; for (int a = 0; a < 3; a++) { for (int k = 0; k < 3; k++) { q[a].x[k] = x[a][k]; q[a].v[k] = v[a][k]; q[a].f[k] = 0; } q[a].type = a > 0; }
  b.insert(b.begin() + 3 * nl, q, q + 3); nl++; born.push_back(nextid++);
}
static void drop(int m) { for (int a = 0; a < 3; a++) b[3 * m + a] = b[3 * (nl - 1) + a]; b.erase(b.begin() + 3 * (nl - 1), b.begin() + 3 * nl); born[m] = born[nl - 1]; born.pop_back(); nl--; }
static vector<array<double, 9>> pool;  // equilibrium single-lipid conformations
static void makepool() {  // ideal-chain sampling by a long single-molecule Langevin run
  auto sb = b; auto sn = nl; auto sborn = born; long sid = nextid; b.clear(); born.clear(); nl = 0; double x[3][3] = {{0, 0, 0}, {.97, 0, 0}, {1.94, 0, 0}}, v[3][3] = {}; put(x, v);
  double c = exp(-dt), s = sqrt(T * (1 - c * c)); build(); forces();
  for (int t = 0; t < 400000; t++) { if (t % 50 == 0) build(); for (auto &p : b) for (int k = 0; k < 3; k++) { p.v[k] += .5 * dt * p.f[k]; double w = c * p.v[k] + s * G(rng); p.x[k] += .5 * dt * (p.v[k] + w); p.v[k] = w; } forces(); for (auto &p : b) for (int k = 0; k < 3; k++) p.v[k] += .5 * dt * p.f[k];
    if (t > 20000 && t % 100 == 0) { array<double, 9> a; for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) a[3 * i + k] = b[i].x[k] - b[0].x[k]; pool.push_back(a); } }
  b = sb; nl = sn; born = sborn; nextid = sid;
}
static double fuel = 0;  // fuel molecules in the reservoir when it is fed at a finite rate
static void header(double t, double U, const long *flux) { int h[4] = {nl, (int)b.size() - 3 * nl, (int)lround(fuel), 0}; fwrite(h, 4, 4, stdout); double d[6] = {t, U, (double)flux[0], (double)flux[1], (double)flux[2], (double)flux[3]}; fwrite(d, 8, 6, stdout); fwrite(born.data(), 8, nl, stdout); for (auto &p : b) { float f[3]; for (int k = 0; k < 3; k++) f[k] = p.x[k]; fwrite(f, 4, 3, stdout); } fflush(stdout); }
static void save(const string &path, long t, const long *flux) {  // state at a frame, written then renamed
  ofstream f(path + ".tmp"); f.precision(17); f << t << ' ' << ftell(stdout) << ' ' << nl << ' ' << b.size() << ' ' << nextid << ' ' << fuel << '\n';
  for (int i = 0; i < 4; i++) f << flux[i] << ' '; f << '\n' << rng << '\n' << G << '\n'; for (long q : born) f << q << ' ';
  for (auto &p : b) { f << '\n' << int(p.type); for (int k = 0; k < 3; k++) f << ' ' << p.x[k] << ' ' << p.v[k]; }
  f.close(); if (f) rename((path + ".tmp").c_str(), path.c_str());
}
static bool resume(const string &path, long &t, long *flux) {
  ifstream f(path); long pos; size_t n; if (!(f >> t >> pos >> nl >> n >> nextid >> fuel)) return false;
  for (int i = 0; i < 4; i++) f >> flux[i]; f >> rng >> G; born.resize(nl); for (long &q : born) f >> q; b.assign(n, Bead());
  for (auto &p : b) { int y; f >> y; p.type = y; for (int k = 0; k < 3; k++) f >> p.x[k] >> p.v[k]; }
  if (!f || ftruncate(fileno(stdout), pos) || fseek(stdout, pos, SEEK_SET)) { fprintf(stderr, "bad checkpoint\n"); exit(4); } return true;
}
int main(int argc, char **argv) {
  map<string, string> o; for (int i = 1; i < argc; i++) { string s = argv[i]; size_t e = s.find('='); o[s.substr(0, e)] = s.substr(e + 1); }
  auto get = [&](string k, double d) { return o.count(k) ? atof(o[k].c_str()) : d; };
  string start = o.count("start") ? o["start"] : "dispersed"; int N = get("n", 1000), ns = get("solutes", 0), inside = get("inside", 0);
  L = get("box", 25); wc = get("wc", 1.6); T = get("T", 1.1); dt = get("dt", .005); attract = get("attract", 1) > 0;
  long steps = get("steps", 100000), every = get("every", 2000); double zf = get("zf", 0), zw = get("zw", 0); int texc = get("texc", 20); double kf = get("kf", 0), kw = get("kw", 0), Bf = get("bf", 1), Bw = get("bw", 1); bool react = kf > 0 || kw > 0; double rcat = get("rcat", 0), feed = get("feed", 0), gap0 = get("gap_start", -1), gap1 = get("gap_end", -1);
  rng.seed((unsigned long)get("seed", 1)); double R0 = get("radius", 0);
  auto lip = [&](const double *c, const double *u) { double x[3][3], v[3][3]; for (int a = 0; a < 3; a++) for (int k = 0; k < 3; k++) { x[a][k] = c[k] + .97 * (1 - a) * u[k]; v[a][k] = sqrt(T) * G(rng); } put(x, v); };
  if (start == "load") { FILE *f = fopen(o["file"].c_str(), "rb"); int h[4]; double d[6]; if (!f || fread(h, 4, 4, f) != 4 || fread(d, 8, 6, f) != 6) return 2; vector<long> ids(h[0]); if (fread(ids.data(), 8, h[0], f) != (size_t)h[0]) return 2; for (int m = 0; m < h[0]; m++) { float q[9]; if (fread(q, 4, 9, f) != 9) return 2; double x[3][3], v[3][3]; for (int a = 0; a < 3; a++) for (int k = 0; k < 3; k++) { x[a][k] = q[3 * a + k]; v[a][k] = sqrt(T) * G(rng); } put(x, v); } fclose(f); }
  else if (start == "vesicle") { double ri = R0 - 1.5, ro = R0 + 1.5; int ni = N * ri * ri / (ri * ri + ro * ro); for (int m = 0; m < N; m++) { bool in = m < ni; int q = in ? m : m - ni, M = in ? ni : N - ni; double z = 1 - 2 * (q + .5) / M, ph = q * M_PI * (3 - sqrt(5.)), s = sqrt(1 - z * z), u[3] = {s * cos(ph), s * sin(ph), z}, c[3], w[3]; for (int k = 0; k < 3; k++) { c[k] = L / 2 + (in ? ri : ro) * u[k]; w[k] = in ? -u[k] : u[k]; } lip(c, w); } }
  else if (start == "cap") { double w = get("cover", .5), ri = R0 - 1.5, ro = R0 + 1.5; int ni = N * ri * ri / (ri * ri + ro * ro); for (int m = 0; m < N; m++) { bool in = m < ni; int q = in ? m : m - ni, M = in ? ni : N - ni; double z = -1 + 2 * w * (q + .5) / M, ph = q * M_PI * (3 - sqrt(5.)), s = sqrt(max(0., 1 - z * z)), u[3] = {s * cos(ph), s * sin(ph), z}, c[3], v[3]; for (int k = 0; k < 3; k++) { c[k] = L / 2 + (in ? ri : ro) * u[k]; v[k] = in ? -u[k] : u[k]; } lip(c, v); } }
  else if (start == "disc") { double a = 1.25; int k = 0; for (int s = 0; k < N; s++) { int q = s; double r = a * .5642 * sqrt(q + .5), ph = q * M_PI * (3 - sqrt(5.)); for (int w = 1; w >= -1 && k < N; w -= 2, k++) { double c[3] = {L / 2 + r * cos(ph), L / 2 + r * sin(ph), L / 2 + 1.5 * w}, u[3] = {0, 0, (double)w}; lip(c, u); } } }
  else { int g = ceil(cbrt((double)N)); double a = L / g; for (int m = 0; m < N; m++) { double u[3], c[3] = {(m % g + .5) * a, (m / g % g + .5) * a, (m / g / g + .5) * a}; unit(u); lip(c, u); } }
  auto addsol = [&](double lo, double hi, int q) { int ok = 0; for (long t = 0; ok < q && t < 50000000; t++) { Bead p; double r2 = 0; for (int k = 0; k < 3; k++) { p.x[k] = L * R(rng); double d = p.x[k] - L / 2; r2 += d * d; p.v[k] = sqrt(T) * G(rng); p.f[k] = 0; } if (r2 < lo * lo || r2 > hi * hi) continue; p.type = 2; bool bad = false; for (auto &e : b) { double s = 0; for (int k = 0; k < 3; k++) { double d = img(p.x[k] - e.x[k]); s += d * d; } if (s < .95) { bad = true; break; } } if (!bad) { b.push_back(p); ok++; } } };
  if (inside) addsol(0, get("rin", R0 - 3.2), inside); if (ns) addsol(get("rout", 0), 1e9, ns);
  if (react || o.count("probe")) makepool(); if (feed > 0) fuel = zf * L * L * L;
  long flux[4] = {0, 0, 0, 0};  // fuel in, fuel out, waste in, waste out
  double c = exp(-dt), s = sqrt(T * (1 - c * c)), Vol = L * L * L; build(); double U = forces();
  // gentle push-off of bad contacts
  for (int t = 0; t < 2000 && start != "load"; t++) { for (auto &p : b) { double f = sqrt(p.f[0] * p.f[0] + p.f[1] * p.f[1] + p.f[2] * p.f[2]), h = min(1e-3, .01 / (f + 1e-9)); for (int k = 0; k < 3; k++) p.x[k] += h * p.f[k]; } if (t % 10 == 0) build(); U = forces(); }
  string ckpt = o.count("ckpt") ? o["ckpt"] : "", probe = o.count("probe") ? o["probe"] : ""; long t0 = 0; bool again = ckpt.size() && resume(ckpt, t0, flux);
  if (again) { build(); U = forces(); } map<int, array<long, 3>> H; long tried[3] = {0, 0, 0};
  for (long t = t0;; t++) {
    if (t % every == 0 && !(again && t == t0)) { header(t * dt, U, flux); if (ckpt.size()) save(ckpt, t, flux); } if (t >= steps) break;
    if (probe.size() && t % 200 == 0) { bin(rc + wc); int nc0 = b.size() - 3 * nl;
      for (int w = 0; w < 2; w++) for (int q = 0; q < (w ? 20000 : nc0 ? 4000 : 0); q++) { double x[3][3], e[3][3], h[3]; frame(e); auto &C = pool[size_t(R(rng) * pool.size())];
        if (!w) { double u[3], a = rcat * cbrt(R(rng)); unit(u); int c0 = 3 * nl + int(R(rng) * nc0); for (int i = 0; i < 3; i++) h[i] = b[c0].x[i] + a * u[i]; } else for (int i = 0; i < 3; i++) h[i] = L * R(rng);
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) x[i][j] = h[j] + C[3 * i] * e[0][j] + C[3 * i + 1] * e[1][j] + C[3 * i + 2] * e[2][j];
        double u = external(x, -1); tried[w]++; if (u < 60) H[(int)floor(u)][w]++; }
      for (int m = 0; m < nl; m++) { double x[3][3]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) x[i][j] = b[3 * m + i].x[j]; tried[2]++; H[(int)floor(external(x, m))][2]++; } }
    // Two reversible reactions, lipid <-> fuel and lipid <-> waste. For reaction r with rate k,
    // activity z and barrier split B:  make  k z V min(B, exp(-dU/T));  break  k min(1, B exp(dU/T)) per lipid,
    // dU being the lipid's interaction energy. make/break = z V exp(-dU/T)/N for any k and B (detailed balance).
    if (react && t % texc == 0) { bool ch = false; double Dt = texc * dt; bin(rc + wc);
      long before = flux[0] - flux[1]; if (feed > 0) { if (!(t * dt >= gap0 && t * dt < gap1)) fuel += feed * Dt; else fuel = 0;  // a gap empties the reservoir
        zf = max(0., fuel) / Vol; }  // ideal fuel: activity = concentration
      int nc0 = b.size() - 3 * nl; double vc = 4 / 3. * M_PI * rcat * rcat * rcat;
      auto near = [&](const double *h) { int c = 0; for (int i = 3 * nl; i < (int)b.size(); i++) { double r2 = 0; for (int j = 0; j < 3; j++) { double d = img(h[j] - b[i].x[j]); r2 += d * d; } c += r2 < rcat * rcat; } return c; };
      for (int r = 0; r < 2; r++) { bool cat = r == 0 && rcat > 0; double Vr = cat ? vc * nc0 : Vol; double k = r ? kw : kf, z = r ? zw : zf, B = r ? Bw : Bf; if (k <= 0) continue;
        poisson_distribution<long> mk(k * z * Vr * B * Dt), br(k * (cat ? nc0 : 1) * max(nl, 1) * Dt); long nm = mk(rng), nb = br(rng);
        for (long q = 0; q < nm + nb; q++) { if (R(rng) * (nm + nb) < nm) { double x[3][3], v[3][3], e[3][3]; frame(e); auto &C = pool[size_t(R(rng) * pool.size())]; double o0[3]; if (cat) { double u[3], q = rcat * cbrt(R(rng)); unit(u); int c0 = 3 * nl + int(R(rng) * nc0); for (int i = 0; i < 3; i++) o0[i] = b[c0].x[i] + q * u[i]; } else for (int i = 0; i < 3; i++) o0[i] = L * R(rng);
            for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { x[i][j] = o0[j] + C[3 * i] * e[0][j] + C[3 * i + 1] * e[1][j] + C[3 * i + 2] * e[2][j]; v[i][j] = sqrt(T) * G(rng); }
            double w = exp(-external(x, -1) / T) / B; if (R(rng) < w) { put(x, v); flux[2 * r]++; ch = true; bin(rc + wc); } }
          else if (nl > 0) { int m = R(rng) * nl; double x[3][3]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) x[i][j] = b[3 * m + i].x[j];
            if (cat && R(rng) * nc0 >= near(x[0])) continue; if (R(rng) < B * exp(external(x, m) / T)) { drop(m); flux[2 * r + 1]++; ch = true; bin(rc + wc); } } } }
      if (feed > 0) fuel -= (flux[0] - flux[1]) - before;  // each lipid made uses one fuel molecule
      if (ch) { build(); forces(); } }
    double mx = 0; for (int i = 0; i < (int)b.size(); i++) { Bead &p = b[i]; double m = 0; for (int k = 0; k < 3; k++) { p.v[k] += .5 * dt * p.f[k]; double w = c * p.v[k] + s * G(rng); p.x[k] += .5 * dt * (p.v[k] + w); p.v[k] = w; double d = p.x[k] - xref[3 * i + k]; m += d * d; } mx = max(mx, m); }
    if (mx > skin * skin / 4) build(); U = forces(); for (auto &p : b) for (int k = 0; k < 3; k++) p.v[k] += .5 * dt * p.f[k];
  }
  if (probe.size()) { ofstream f(probe); f << "dU,near_catalyst,anywhere,present\ntried," << tried[0] << ',' << tried[1] << ',' << tried[2] << '\n'; for (auto &q : H) f << q.first << ',' << q.second[0] << ',' << q.second[1] << ',' << q.second[2] << '\n'; }
}
