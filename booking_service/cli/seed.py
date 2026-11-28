import argparse


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Генерирует тестовые объекты недвижимости для booking-service."
    )
    parser.add_argument(
        "--count",
        type=int,
        default=10,
        help="сколько объектов недвижимости сгенерировать (по умолчанию: 10)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="не выводить объекты построчно, только итоговое количество",
    )
    return parser.parse_args(argv)


def seed(count: int, dry_run: bool = False) -> int:
    for i in range(1, count + 1):
        if not dry_run:
            print(f"Объект №{i}: сгенерирован")
    print(f"Итого сгенерировано объектов: {count}")
    return count


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    seed(args.count, args.dry_run)


if __name__ == "__main__":
    main()
