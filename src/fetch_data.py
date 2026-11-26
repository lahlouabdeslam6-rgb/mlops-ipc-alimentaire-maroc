"""Récupère les ressources HCP épinglées et contrôle leurs empreintes."""
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen


BASE = "https://data.gov.ma/data/dataset/7582f4fb-f157-414b-814a-4c1b474b8d87/resource"
FILES = {
    "I_I4166_data.xlsx": (
        "bd692621-d8ba-4463-8d43-e66c3313ae59/download/i_i4166_data.xlsx",
        "082c44b67815dc5242921d55be7df871b3ac6e57751b43d588315139ce2a8973",
    ),
    "I_I4166_metadata.xlsx": (
        "28d58149-01a1-4aaa-8886-e74ebe91d072/download/i_i4166_metadata.xlsx",
        "93c06bf482504b9b51bb116fc33f504d2175a88d4dc5b934a276a6dabb15e0cd",
    ),
}


def fetch():
    folder = Path("data/raw")
    folder.mkdir(parents=True, exist_ok=True)
    for name, (resource, expected) in FILES.items():
        path = folder / name
        if path.exists():
            content = path.read_bytes()
        else:
            request = Request(f"{BASE}/{resource}", headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(request, timeout=30) as response:
                content = response.read()
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Empreinte HCP différente de la version validée : {name}")
        if not path.exists():
            path.write_bytes(content)
        print(f"Source vérifiée : {name}")


if __name__ == "__main__":
    fetch()
