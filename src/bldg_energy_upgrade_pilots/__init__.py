"""Design retrofit pilots whose savings can actually be detected, and say up front what they must collect."""
from .designs import Window, phased_rollout
from .plan import render_plan
from .power import SampleSize, achieved_power, minimum_detectable_effect, sample_size
from .priors import Prior, get_prior, load_priors

__version__ = "0.2.0"
__all__ = [
           "Prior",
           "SampleSize",
           "Window",
           "__version__",
           "achieved_power",
           "get_prior",
           "load_priors",
           "minimum_detectable_effect",
           "phased_rollout",
           "render_plan",
           "sample_size",
]
