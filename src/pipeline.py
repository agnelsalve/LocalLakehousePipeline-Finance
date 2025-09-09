from prefect import flow, task
import os

@task
def extract():
    os.system("python src/extract.py")

@task
def transform():
    os.system("python src/transform.py")

@task
def load():
    os.system("python src/load.py")

@flow(name="Finance Lakehouse Pipeline")
def run_pipeline():
    extract()
    transform()
    load()

if __name__ == "__main__":
    run_pipeline()
