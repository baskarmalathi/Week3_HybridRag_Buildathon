from bs4 import BeautifulSoup

with open("data/source.html", "rb") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

for text in soup.find_all(string=True):

    if text.strip().lower() == "kerala":

        element = text.parent

        print("\nELEMENT:")
        print(element.prettify()[:1000])

        print("\nPARENT:")
        print(element.parent.prettify()[:2000])

        print("\nGRANDPARENT:")
        print(element.parent.parent.prettify()[:3000])

        break
