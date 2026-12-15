from pathlib import Path
base_dir = Path(__file__).parent
log_file = base_dir/"application.log"


def stream_error_logs(filepath:str, keyword:str):
    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            if keyword in line:
                print(line, end="")

if __name__ == "__main__":
    stream_error_logs(log_file,"ERROR")