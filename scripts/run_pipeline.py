import subprocess
import sys

files= ["scripts/generate_data.py",
        "scripts/quality_checks.py",
        "scripts/run_queries.py",
        "scripts/make_charts.py"
        ]

for file in files: 
    print(f"Running {file}...")
    subprocess.run([sys.executable, file], check=True)

print("Pipeline finished successfully")