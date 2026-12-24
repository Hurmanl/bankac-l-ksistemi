"""Portföy kayıp simülasyonu. EL = PD x LGD x EAD. Bağımlılık: tek faktörlü Gauss kopulası (rho=0: bağımsız)."""
import numpy as np
from scipy.stats import norm


def simulate(pd_, ead, lgd=0.45, n_sim=10_000, rho=0.0, seed=42, pd_multiplier=1.0):
    pd_ = np.clip(np.asarray(pd_, float) * pd_multiplier, 1e-6, 1 - 1e-6)
    ead = np.asarray(ead, float)
    if len(pd_) == 0 or len(pd_) != len(ead):
        raise ValueError("PD ve EAD aynı uzunlukta ve boş olmayan diziler olmalıdır.")
    if not (0 <= lgd <= 1 and 0 <= rho < 1 and n_sim >= 1):
        raise ValueError("LGD 0-1, rho 0-1 (1 hariç), simülasyon sayısı en az 1 olmalıdır.")
    rng = np.random.default_rng(seed)
    cut = norm.ppf(pd_).astype(np.float32)
    w = (ead * lgd).astype(np.float32)
    losses = np.empty(n_sim)
    chunk = max(1, 2_000_000 // len(pd_))
    for start in range(0, n_sim, chunk):
        k = min(chunk, n_sim - start)
        z = rng.standard_normal((k, 1), dtype=np.float32)          # ortak ekonomik faktör
        e = rng.standard_normal((k, len(pd_)), dtype=np.float32)   # borçluya özgü
        latent = np.sqrt(rho, dtype=np.float32) * z + np.sqrt(1 - rho, dtype=np.float32) * e
        losses[start:start + k] = (latent < cut) @ w
    var95, var99 = np.quantile(losses, [0.95, 0.99])
    return dict(losses=losses, expected_analytic=float(np.sum(pd_ * lgd * ead)), mean=float(losses.mean()),
                std=float(losses.std()), p95=float(var95), p99=float(var99), exposure=float(ead.sum()),
                es99=float(losses[losses >= var99].mean()))


STRESS = {"Baz senaryo": dict(pd_multiplier=1.0), "Hafif stres (PD x1,25)": dict(pd_multiplier=1.25),
          "Sert stres (PD x1,5)": dict(pd_multiplier=1.5), "Aşırı stres (PD x2)": dict(pd_multiplier=2.0)}
