#!/usr/bin/env python3
"""
模型训练入口脚本
"""
import argparse
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.predictor.trainer import train_models


def main():
    parser = argparse.ArgumentParser(description="训练AI预测模型")
    parser.add_argument("--data-dir", type=str, default="data/mock", help="数据目录")
    parser.add_argument("--model-dir", type=str, default="data/models", help="模型输出目录")
    parser.add_argument("--epochs", type=int, default=50, help="训练轮数")
    parser.add_argument("--batch-size", type=int, default=32, help="批次大小")
    args = parser.parse_args()

    print("=" * 50)
    print("智慧小店 AI省电省水系统 - 模型训练")
    print("=" * 50)

    train_models(
        data_dir=args.data_dir,
        model_dir=args.model_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
    )

    print("\n训练完成! 模型已保存到:", args.model_dir)


if __name__ == "__main__":
    main()
