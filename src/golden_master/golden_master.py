import contextvars
import difflib
import enum
import functools
import inspect
from pathlib import Path

golden_master_session = contextvars.ContextVar("golden_master_session")

class GoldenMasterData:
    input: str
    output: str


def golden_master_result(input: str, output: str):
    session = golden_master_session.get()
    captured_data = GoldenMasterData()
    captured_data.input = input
    captured_data.output = output
    session.append(captured_data)

class GoldenMasterMode(enum.Enum):
    CREATE = "CREATE"
    APPEND = "APPEND"
    COMPARE = "COMPARE"

def golden_master(mode: GoldenMasterMode = GoldenMasterMode.COMPARE):
    def golden_master_inner(func):

        def build_test_results(data: GoldenMasterData) -> str:
            result = []
            for index, single_data in enumerate(data):
                result.append(f"=== TEST #{index} ===\n")
                result.append("INPUT:\n")
                result.append(single_data.input)
                result.append("\n")
                result.append("OUTPUT:\n")
                result.append(single_data.output)
                result.append("\n\n")
            return "".join(result)

        def persist_test_results(file, data: GoldenMasterData):
            file.write(build_test_results(data))

        def compare_test_results(file, data: GoldenMasterData):
            result = build_test_results(data).split("\n")
            expected = file.read().split("\n")
            if result != expected:
                diff = list(difflib.unified_diff(expected, result, "Expected golden master", "Current output", lineterm='\n'))
                if len(diff) > 0:
                    for line in diff:
                        print(line)
                raise Exception("Golden master: Expected data differs from current result")

        def get_file() -> Path:
            current_file = Path(inspect.getfile(func)).resolve()
            current_directory = current_file.parent
            golden_master_path = current_directory / "golden_masters"
            golden_master_path.mkdir(parents=False, exist_ok=True)
            return golden_master_path / f"{current_file.stem}__{func.__name__}.txt"


        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Add the wrapper data to the function so that it can be used inside to
            # capture input and output
            token = golden_master_session.set(wrapper.data)
            try:
                func(*args, **kwargs)
            finally:
                golden_master_session.reset(token)

            target_file = get_file()

            if wrapper.mode == GoldenMasterMode.CREATE:
                with open(target_file, "w") as file:
                    persist_test_results(file, wrapper.data)
            elif wrapper.mode == GoldenMasterMode.APPEND:
                with open(target_file, "a") as file:
                    persist_test_results(file, wrapper.data)
            elif wrapper.mode == GoldenMasterMode.COMPARE:
                with open(target_file, "r") as file:
                    compare_test_results(file, wrapper.data)

        wrapper.mode = mode
        wrapper.data = []
        return wrapper
    return golden_master_inner
