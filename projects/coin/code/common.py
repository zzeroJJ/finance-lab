import numpy as np,pandas as pd
from scipy.stats import norm,skew,kurtosis
def dsr(r,trial_sr_ann,A=365):
    """Deflated Sharpe (Bailey&LdP 2014). r: daily returns of chosen strategy; trial_sr_ann: annualized SRs of all trials so far."""
    sr=r.mean()/r.std();T=len(r);N=len(trial_sr_ann)
    V=np.var(np.array(trial_sr_ann)/np.sqrt(A),ddof=1) if N>1 else 0
    g=0.5772156649
    sr0=np.sqrt(V)*((1-g)*norm.ppf(1-1/N)+g*norm.ppf(1-1/(N*np.e))) if N>1 else 0
    g3=skew(r);g4=kurtosis(r,fisher=False)
    z=(sr-sr0)*np.sqrt(T-1)/np.sqrt(1-g3*sr+(g4-1)/4*sr**2)
    return dict(dsr=float(norm.cdf(z)),sr0_ann=float(sr0*np.sqrt(A)),n_trials=N)
