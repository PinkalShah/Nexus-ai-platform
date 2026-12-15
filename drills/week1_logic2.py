def stream_error_logs(filepath:str, keyword:str):
    with open(filepath, "r") as file:
        for line in file:
            print(line)

if __name__ == "__main__":
    stream_error_logs("/home/pinkal-shah/Desktop/nexus-ai-platform/drills/application.log","ERROR")