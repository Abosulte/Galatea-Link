"""Prepare or start a dedicated 408 Link profile on Linux or Windows."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def prepare(args, root: Path) -> None:
    import yaml
    from model_protocols import load_model_backend
    from service.deck_repository import LinkDeckRepository
    from service.model_repository import LinkModelRepository
    from service.package_decks import install_package_decks

    config_path = root / "config.yaml"
    if config_path.exists():
        raise ValueError(f"配置已存在，请保留或使用新目录: {config_path}")
    cdb = args.cdb.resolve(strict=True)
    root.mkdir(parents=True, exist_ok=True)
    package = args.package.resolve(strict=True)
    repository = LinkModelRepository(root)
    result = repository.import_gkg(package, package.name)
    models = [record for record in result["models"]
              if record["format"] == "onnx" and record["protocol_schema_revision"] == 17]
    if not models:
        raise ValueError("需要包含 V4 修订 17 ONNX 的 408 GKG 部署包")
    model = max(models, key=lambda record: record["iteration"])
    assets = root / result["assets_path"]
    target_cdb = root / "cards.cdb"
    if not target_cdb.exists():
        shutil.copyfile(cdb, target_cdb)
    elif cdb.read_bytes() != target_cdb.read_bytes():
        raise ValueError(f"数据目录已有不同卡库: {target_cdb}")
    backend = load_model_backend(repository.model_root / model["primary"],
                                 asset_path=assets, onnx_intra_op_threads=2)
    backend.encoder.assets.close()
    archive_id = result["content"]["archive_id"]
    if archive_id:
        install_package_decks(root, archive_id)
    decks = LinkDeckRepository(root).discover()
    deck = next((item for item in decks if item["deck_ref"] == args.deck), None) if args.deck else next(iter(decks), None)
    if deck is None:
        raise ValueError("没有可选卡组，请使用含卡组附件的 GKG 或先将 YDK 放入数据目录的 decks")
    config = yaml.safe_load((ROOT / "config.example.yaml").read_text(encoding="utf-8"))
    config["server"].update(host=args.host, port=args.port, password=args.room)
    config["agent"].update(name="Galatea_408", deck=deck["deck_ref"])
    config["model"].update(weights_path=f"./models/{model['primary']}",
                           assets_path=result["assets_path"], expected_model_id=model["model_id"],
                           protocol="v4", inference_backend="onnxruntime", onnx_intra_op_threads=2)
    config["decision"]["mode"] = "core_only"
    with config_path.open("x", encoding="utf-8") as stream:
        yaml.safe_dump(config, stream, allow_unicode=True, sort_keys=False)
    print(f"408 准备完成。模型 {model['primary']}，已备 {len(decks)} 套卡组。")
    print(f"配置 {config_path}")


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data-dir", type=Path, default=ROOT / "data" / "408")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("setup", parents=[common])
    setup.add_argument("--package", type=Path, required=True)
    setup.add_argument("--cdb", type=Path, required=True)
    setup.add_argument("--host", default="127.0.0.1")
    setup.add_argument("--port", type=int, default=7911)
    setup.add_argument("--room", default="")
    setup.add_argument("--deck")
    commands.add_parser("start", parents=[common])
    args = parser.parse_args()
    root = args.data_dir.expanduser().resolve()
    os.environ["GALATEA_LINK_DATA_DIR"] = str(root)
    if args.command == "setup":
        prepare(args, root)
    else:
        from service.http_api import run_http_service
        config = root / "config.yaml"
        if not config.is_file():
            parser.error("408 配置不存在，请先执行 setup")
        run_http_service(config)


if __name__ == "__main__":
    main()
