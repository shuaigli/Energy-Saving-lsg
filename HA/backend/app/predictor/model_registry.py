"""
模型版本管理 - 灰度对比、一键回滚
"""
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from app.common.logger import setup_logger

logger = setup_logger(__name__)


class ModelRegistry:
    """模型版本管理"""

    def __init__(self, model_dir: str = "data/models"):
        self.model_dir = Path(model_dir)
        self.registry_file = self.model_dir / "registry.json"
        self._load_registry()

    def _load_registry(self):
        """加载注册表"""
        if self.registry_file.exists():
            with open(self.registry_file, "r") as f:
                self.registry = json.load(f)
        else:
            self.registry = {
                "versions": [],
                "active_version": None,
                "canary_version": None,  # 灰度版本
            }

    def _save_registry(self):
        """保存注册表"""
        with open(self.registry_file, "w") as f:
            json.dump(self.registry, f, indent=2, ensure_ascii=False)

    def register_version(
        self,
        version: str,
        metrics: Dict,
        model_files: List[str],
    ) -> str:
        """注册新版本"""
        version_dir = self.model_dir / f"v_{version}"
        version_dir.mkdir(exist_ok=True)

        # 复制模型文件
        for f in model_files:
            src = self.model_dir / f
            if src.exists():
                shutil.copy2(src, version_dir / f)

        entry = {
            "version": version,
            "created_at": datetime.utcnow().isoformat(),
            "metrics": metrics,
            "files": model_files,
        }

        self.registry["versions"].append(entry)
        self._save_registry()

        logger.info(f"模型版本已注册: {version}")
        return version

    def set_active(self, version: str):
        """设置活跃版本"""
        versions = [v["version"] for v in self.registry["versions"]]
        if version not in versions:
            raise ValueError(f"版本不存在: {version}")

        self.registry["active_version"] = version
        self._save_registry()
        logger.info(f"活跃版本切换: {version}")

    def set_canary(self, version: Optional[str], traffic_pct: float = 0.1):
        """设置灰度版本"""
        self.registry["canary_version"] = version
        self.registry["canary_traffic_pct"] = traffic_pct
        self._save_registry()
        if version:
            logger.info(f"灰度版本: {version} ({traffic_pct*100}% 流量)")

    def rollback(self) -> str:
        """回滚到上一版本"""
        versions = self.registry["versions"]
        if len(versions) < 2:
            raise ValueError("无可回滚版本")

        current = self.registry["active_version"]
        # 找到上一个版本
        prev_version = None
        for v in reversed(versions):
            if v["version"] != current:
                prev_version = v["version"]
                break

        if prev_version:
            self.set_active(prev_version)
            logger.info(f"已回滚到版本: {prev_version}")
        return prev_version

    def get_active_model_path(self) -> Path:
        """获取活跃模型路径"""
        version = self.registry.get("active_version")
        if version:
            return self.model_dir / f"v_{version}"
        return self.model_dir

    def list_versions(self) -> List[Dict]:
        """列出所有版本"""
        return self.registry["versions"]


# 全局实例
registry = ModelRegistry()
