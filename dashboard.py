import csv
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).with_name("sensor_log.csv")


def main():
    with CSV_PATH.open(newline="", encoding="utf-8") as file:
        records = [
            (row["시간"], float(row["온도"]))
            for row in csv.DictReader(file)
        ]

    count = len(records)
    average = sum(temperature for _, temperature in records) / count if count else 0
    highest_time, highest_temperature = max(
        records, key=lambda record: record[1], default=("-", 0)
    )
    alerts = sum(temperature > THRESHOLD for _, temperature in records)

    print("스마트 공장 온도 관제판")
    print(f"전체 기록 수: {count}개")
    print(f"평균 온도: {average:.1f}도")
    print(f"가장 높은 온도: {highest_temperature:.1f}도 ({highest_time})" if count else "가장 높은 온도: 기록 없음")
    print(f"기준값({THRESHOLD}도) 초과 횟수: {alerts}회")

    print()
    print("온도 상황판")
    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar = "■" * max(0, int(temperature - 45))
        warning = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {bar}{warning}")


if __name__ == "__main__":
    main()
