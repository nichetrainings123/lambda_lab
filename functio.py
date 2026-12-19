
import boto3
import urllib.parse
from PIL import Image
import io
import os

s3 = boto3.client("s3")

def lambda_handler(event, context):

    for record in event["Records"]:

        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

        # Download image
        response = s3.get_object(Bucket=bucket, Key=key)
        image = Image.open(response["Body"])

        # Convert image to RGB
        image = image.convert("RGB")

        # Crop image into square
        width, height = image.size
        size = min(width, height)

        left = (width - size) // 2
        top = (height - size) // 2

        image = image.crop((
            left, top, left + size, top + size
        ))

        # Resize image
        image = image.resize((600, 600))

        # Save image in memory
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=85)

        # Upload processed image
        output.seek(0)

        filename = os.path.splitext(key)[0] + ".jpg"

        s3.put_object(
            Bucket="snapshot-887771820895-us-east-1-an",
            Key="headshots/" + filename,
            Body=output,
            ContentType="image/jpeg"
        )

        print("Headshot created:", filename)

    return {
        "statusCode": 200,
        "body": "Image cropped and uploaded successfully"
    }
