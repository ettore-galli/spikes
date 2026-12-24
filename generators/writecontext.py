import contextlib
from typing import Generator, List, Any

OUTFILE = "output/my-output.txt"


def coroutine_writer(output_file: str) -> Generator:
    with open(output_file, mode="w") as file:
        while True:
            rows: List[Any] = (yield)
            for row in rows:
                file.write(f"{row}\n")


@contextlib.contextmanager
def writer_context(output_file: str):
    writer = coroutine_writer(output_file)
    writer.__next__()
    yield writer
    writer.close()


def generate_data() -> Generator[str, None, None]:
    for i in range(100):
        yield [{"id": f"{i}.{x}", "descr": f"Item N° {i}.{x}"} for x in range(10)]


def write_main():
    with writer_context(output_file=OUTFILE) as writer:
        for items_batch in generate_data():
            writer.send(items_batch)


if __name__ == "__main__":
    write_main()
