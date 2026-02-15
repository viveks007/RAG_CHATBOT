from flask import Flask, request, render_template_string
from src.utils import load_model, load_faiss, load_metadata, retrieve_with_citations

app = Flask(__name__)

MODEL = None
INDEX = None
METADATA = None


@app.before_request
def ensure_resources_loaded():
  global MODEL, INDEX, METADATA
  if MODEL is None or INDEX is None or METADATA is None:
    MODEL = load_model()
    INDEX = load_faiss()
    METADATA = load_metadata()


TEMPLATE = """
<html>
  <body>
    <h2>Simple RAG Retrieval</h2>
    <form method="post">
      <input name="q" style="width:70%" placeholder="Enter query" />
      <button type="submit">Search</button>
    </form>
    {% if results %}
      <h3>Results</h3>
      <ul>
      {% for r in results %}
        <li><b>{{r.source}}</b> (dist={{r.dist|round(3)}})<br>{{r.snippet}}</li>
      {% endfor %}
      </ul>
    {% endif %}
  </body>
</html>
"""


@app.route('/', methods=['GET', 'POST'])
def home():
  results = None
  if request.method == 'POST':
    q = request.form.get('q', '').strip()
    if q:
      # ensure resources are loaded (fallback if server hooks differ)
      global MODEL, INDEX, METADATA
      if MODEL is None or INDEX is None or METADATA is None:
        MODEL = load_model()
        INDEX = load_faiss()
        METADATA = load_metadata()
      results = retrieve_with_citations(q, MODEL, INDEX, METADATA, k=5)
      # normalize for template
      results = [{"source": r.get('source'), "dist": r.get('dist'), "snippet": r.get('snippet')} for r in results]
  return render_template_string(TEMPLATE, results=results)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
