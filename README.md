# Paper2rep

An agentic workflow that takes your research query and uses LLM to create   
- a structured evidence table (CSV/JSONL) and   
- a polished Markdown report   

## Setup   

I used a local LLM: phi3:mini via Ollama   
You can download Ollama at ollama.com/download, use ```ollama pull phi3:mini``` to get the phi3:mini model, and use ```ollama serve``` to run the framework.   

### Quickstart  
```bash
#Activate environment
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

#Minimal form for usage
python -m scout "your query" 

#See all available options
python -m scout -h

#Example with optional (and default) arguments
python -m scout "your query" --topk 20 --target 15 --model "phi3:mini" --output_dir "out"
```

## The workflow   
1. First, you provide the query string (your research question/keywords) with optional settings   
2. The program calls the Sematic Scholar search API with the query. It fetches a list of papers with fields corresponding to (title, year, DOI, URL, abstract). In case of errors with fetching data, the program uses an exponential backoff + small uniform jitter strategy to wait before retrying    
3. Each paper from the list of papers is evaluated. Duplicate papers and papers with too-short abstracts are rejected. The rest are passed as inputs to the LLM. The LLM takes each paper and evaluates the material, key claim, and evidence text supporting the key claim   
4. The LLM produces a JSON output containing title, year, DOI, URL, material, key claim, and evidence text that gets coverted to a pydantic object with the corresponding fields. If there are errors parsing, the LLM uses a different repair prompt that contains the original prompt and the error message to parse better. A subsequent error results in rejection   
5. The list of rows of paper metadata (title, year, DOI, URL, material, key claim, and evidence text) are then written to outputs.csv and outputs.jsonl in the output directory   
6. The LLM also creates a report of its overall findings after being provided the list of rows of paper metadata. The output is written to report.md in the output directory     

### Folder structure   
```
./
├─ README.md                
├─ requirements.txt   
├─ .venv/                   # Virtual environment that you create 
├─ .gitignore
├─ LICENSE 
├─ scout/                   # core package
|  ├─ __init__.py           
│  ├─ __main__.py           # `python -m scout ...` entrypoint
│  ├─ cli.py                # argparse CLI
│  ├─ all_agents.py         # loop: search → extract → validate → stop
│  ├─ misc.py               # Semantic Scholar API calls (+ backoff)
│  ├─ llm.py                # Ollama client + JSON parsing
│  └─ schemas.py            # Pydantic model    
└─ out/                     # runtime outputs that you create
    ├─ outputs.csv                 
    ├─ outputs.jsonl              
    └─ report.md                 
```
