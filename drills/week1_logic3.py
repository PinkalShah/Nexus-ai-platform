import time
import tracemalloc
from pathlib import Path
from functools import wraps 


base_dir = Path(__file__).parent
file_path = base_dir/"file-sample_150kB.pdf"



def profile_stage(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        tracemalloc.start()
        start = time.perf_counter()
        
        result = func(*args, **kwargs)

        end = time.perf_counter()
        current,peak = tracemalloc.get_traced_memory()
        peak_kb = peak / 1024
        tracemalloc.stop()
        execution_time = (end -start)*1000
        print(f"Execution Time: {execution_time:.2f} ms")
        print(f"Peak memory used : {peak_kb: .2f} KB")

        return result
    return wrapper



# @profile_stage
# def read_document():
#     print("Reading document...")
# read_document()

# @profile_stage
# def clean_document():
#     print("Cleaning document...")
# clean_document()

# @profile_stage
# def generate_embedding():
#     print("Generating embedding...")
# generate_embedding()

# @profile_stage
# def download_file():
#     print("Downloading file...")

# download_file()

@profile_stage
def process_document(filename, pages):
    print(f"Processing {filename}")
    return pages * 2

result = process_document(file_path, 4)
print("Result:", result)