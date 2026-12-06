"""Central policy: switches, approvals and budgets from config/studio.yml.

Admission control is deliberately conservative: any job that would spend money, upload,
or exceed the Actions-minute allowance is refused unless the policy file says otherwise.
"""
from __future__ import annotations

import functools
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


@functools.lru_cache(maxsize=1)
def load_policy(path: str | None = None) -> dict:
    p = Path(path) if path else ROOT / "config" / "studio.yml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))


class PolicyError(RuntimeError):
    """Raised when an action is not authorised. Never caught to continue silently."""


def paused(pol: dict | None = None) -> bool:
    pol = pol or load_policy()
    return bool(pol["switches"]["pause"]) or (ROOT / "PAUSE").exists()


def require_not_paused(pol: dict | None = None) -> None:
    if paused(pol):
        raise PolicyError("Studio is paused (config switch or PAUSE file).")


def require_spend(amount_gbp: float, pol: dict | None = None) -> None:
    pol = pol or load_policy()
    if amount_gbp <= 0:
        return
    if pol["approvals"]["spend_gbp_authorised"] <= 0:
        raise PolicyError(f"Job needs £{amount_gbp:.2f} but no spending is authorised (free resources only).")
    if amount_gbp > pol["budget"]["per_job_cap_gbp"]:
        raise PolicyError(f"£{amount_gbp:.2f} exceeds the per-job cap £{pol['budget']['per_job_cap_gbp']:.2f}.")


def require_upload(job_id: str, visibility: str, pol: dict | None = None) -> None:
    pol = pol or load_policy()
    require_not_paused(pol)
    if not pol["switches"]["publish_enabled"]:
        raise PolicyError("Publishing is disabled (switches.publish_enabled=false).")
    if visibility == "private":
        if not pol["approvals"]["private_test_uploads"]:
            raise PolicyError("Private test uploads are not yet approved by the owner.")
    elif visibility in ("public", "unlisted", "scheduled"):
        if job_id not in pol["approvals"]["public_release"]:
            raise PolicyError(f"{job_id} is not in approvals.public_release.")
    else:
        raise PolicyError(f"Unknown visibility {visibility!r}.")


def require_kind(kind: str, pol: dict | None = None) -> None:
    """Owner 2026-12-06: "stop making any more films and only post shorts". Long films are refused unless
    switches.long_films is set back to true by the owner."""
    pol = pol or load_policy()
    if kind != "short" and not pol["switches"].get("long_films", False):
        raise PolicyError(f"Shorts only (owner 2026-12-06): {kind!r} jobs are off (switches.long_films=false).")


def require_minutes(used_this_month: float, job_estimate: float, pol: dict | None = None) -> None:
    pol = pol or load_policy()
    b = pol["budget"]
    if job_estimate > b["actions_minutes_per_job_cap"]:
        raise PolicyError(f"Job estimate {job_estimate:.0f} min exceeds per-job cap {b['actions_minutes_per_job_cap']}.")
    if used_this_month + job_estimate > b["actions_minutes_monthly_cap"]:
        raise PolicyError(
            f"Studio has used {used_this_month:.0f} of {b['actions_minutes_monthly_cap']} Actions minutes this month; "
            f"a {job_estimate:.0f}-minute job would exceed it."
        )
