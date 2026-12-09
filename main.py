import subprocess
import sys

scripts = [
    "test_s3_connection.py",
    "test_postgres_connection.py",
    "inspect_csv.py",
    "load_data.py"
]

for script in scripts:

    print(f"\nRunning {script}...", flush=True)

    try:
        subprocess.run(
            [sys.executable, script],
            check=True
        )

        print(f"SUCCESS: {script}")

    except subprocess.CalledProcessError as e:

        print(f"FAILED: {script}")
        print(f"Exit code: {e.returncode}")
        print("Pipeline stopped due to an error.")

        sys.exit(1)

print("\nPipeline completed successfully!")