"""ChatMini runtime package for WeChat Mini Program planning, sensors, BLE, and DevTools CLI."""

from .audit import audit_project
from .capabilities import BLE_CONTRACT, CAPABILITIES, list_capabilities, plan_mini
from .devtools_runtime import devtools_status, install_devtools, load_wechat_devtools_spec, run_devtools_cli
from .scaffold import scaffold_project

__all__ = [
    "BLE_CONTRACT",
    "CAPABILITIES",
    "audit_project",
    "devtools_status",
    "install_devtools",
    "list_capabilities",
    "load_wechat_devtools_spec",
    "plan_mini",
    "run_devtools_cli",
    "scaffold_project",
]
