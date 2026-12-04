import urllib.request, urllib.parse, json, time, sys
UA={"User-Agent":"tcc-msl/1.0"}
def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return json.load(r)
        except Exception as e:
            err=e; time.sleep(3*(i+1))
    raise err
MS = '(microservice OR "micro service")'
LLM = ('("large language model" OR LLM OR "language model" OR "generative AI" OR "gen AI" OR genAI OR "generative artificial intelligence" '
       'OR GPT OR ChatGPT OR "foundation model" OR "AI agent" OR "agentic AI" OR transformer OR BERT OR LLaMA OR copilot '
       'OR "retrieval-augmented generation" OR "generative model" OR "prompt engineering" OR "multi-agent")')
q = MS + " AND " + LLM
sel = "id,doi,title,publication_year,publication_date,type,type_crossref,language,primary_location,locations,authorships,abstract_inverted_index,cited_by_count,open_access,biblio,ids,keywords,indexed_in"
base = "https://api.openalex.org/works?filter=" + urllib.parse.quote("title_and_abstract.search:"+q, safe=":,") + "&per-page=200&select=" + sel
cursor="*"; n=0
out = open(sys.argv[1], "w", encoding="utf-8")
while cursor:
    d = get(base + "&cursor=" + urllib.parse.quote(cursor))
    for w in d["results"]:
        out.write(json.dumps(w, ensure_ascii=False)+"\n"); n+=1
    cursor = d["meta"].get("next_cursor")
    print(n, "/", d["meta"]["count"], flush=True)
    if not d["results"]: break
out.close()

