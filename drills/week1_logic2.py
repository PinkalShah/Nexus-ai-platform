from pathlib import Path
base_dir = Path(__file__).parent
log_file = base_dir/"application.log"


def stream_error_logs(filepath:str, keyword:str):
    with open(filepath, "r", encoding="utf-8") as file:
        for index, line in enumerate(file,start=1):
            if keyword in line:
                yield index, line

if __name__ == "__main__":
    for line_num, line in stream_error_logs(log_file, "ERROR"):
        print(line_num, line, end="")