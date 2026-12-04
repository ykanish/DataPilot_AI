from backend.api_service import upload_dataset

with open("data/SampleSuperstore.csv", "rb") as file:
    class UploadedFile:
        name = "SampleSuperstore.csv"
        type = "text/csv"

        def getvalue(self):
            return file.read()

    result = upload_dataset(UploadedFile())

print(result)