from google.cloud import bigquery

def main():
    client = bigquery.Client()

    print("Authenticated project:", client.project)

    datasets = list(client.list_datasets())
    print("Datasets found:")

    for ds in datasets:
        print(f" - {ds.dataset_id}")

if __name__ == "__main__":
    main()
