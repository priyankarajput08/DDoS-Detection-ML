import argparse
import concurrent.futures
import time
import urllib.request
import urllib.error

from collections import Counter

# Accept client ID
parser = argparse.ArgumentParser()

parser.add_argument(
    "--id",
    required=True,
    choices=["A", "B", "C"]
)

args = parser.parse_args()

URL = "http://127.0.0.1:5000/work"


# Function to send one request
def send(_):

    req = urllib.request.Request(
        URL,
        headers={"X-Lab-Client": args.id}
    )

    start = time.monotonic()

    try:

        with urllib.request.urlopen(
            req,
            timeout=2
        ) as response:

            status = response.status

    except urllib.error.HTTPError as error:

        status = error.code

    except Exception:

        status = "timeout/error"

    return status, round(
        (time.monotonic() - start) * 1000,
        1
    )


# Send maximum 12 requests using 2 threads
with concurrent.futures.ThreadPoolExecutor(
    max_workers=2
) as pool:

    results = list(
        pool.map(send, range(12))
    )


# Display results
print("Client:", args.id)

print(
    "HTTP status counts:",
    dict(Counter(code for code, _ in results))
)

print(
    "Mean latency (ms):",
    round(
        sum(ms for _, ms in results) / len(results),
        1
    )
)