import logging
from pathlib import Path

from src.extract import extract
from src.load import export_queues, load
from src.rules import route
from src.transform import transform


def main():
    Path("output").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("output/pipeline.log")])
    try:
        raw = extract()
        clean, rejects = transform(raw)
        routed = route(clean)
        load({**clean, "routed_leads": routed, "rejects": rejects})
        export_queues(routed)
        rejects.to_csv("output/rejects.csv", index=False)
        for name, df in raw.items():
            logging.info("%s: in=%d out=%d", name, len(df), len(clean[name]))
        logging.info("routed=%d rejected=%d", len(routed), len(rejects))
        for name, df in clean.items():
            logging.info("loaded %s=%d", name, len(df))
        for team, count in routed["team"].value_counts().items():
            logging.info("queue %s=%d", team, count)
    except Exception:
        logging.exception("Pipeline failed")
        raise


if __name__ == "__main__":
    main()