import requests

def test_languagetool():
    url = "https://api.languagetoolplus.com/v2/check"
    data = {
        'text': 'This are a sentence with bad grammer.',
        'language': 'en-US'
    }
    
    response = requests.post(url, data=data)
    if response.status_code == 200:
        result = response.json()
        print("Success!")
        print(f"Number of errors: {len(result.get('matches', []))}")
        for match in result.get('matches', []):
            print(f"- {match['message']} ({match['shortMessage'] if 'shortMessage' in match else ''}) at '{match['context']['text'][match['context']['offset']:match['context']['offset']+match['context']['length']]}'")
    else:
        print(f"Failed: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_languagetool()
