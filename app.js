document.getElementById('summarize-btn').addEventListener('click', async () => {
  const text = document.getElementById('text-input').value;
  const numSentences = document.getElementById('sentence-count').value;
  const resultDiv = document.getElementById('result');

  if (text.trim().length < 50) {
    resultDiv.innerHTML = '<p class="error">Paste in a longer piece of text (at least a few sentences).</p>';
    return;
  }

  resultDiv.innerHTML = '<p class="loading">Summarizing...</p>';

  const res = await fetch('/api/summarize', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text, num_sentences: parseInt(numSentences)})
  });
  const data = await res.json();

  if (!res.ok) {
    resultDiv.innerHTML = `<p class="error">${data.error}</p>`;
    return;
  }

  resultDiv.innerHTML = `
    <div class="card">
      <h2>Summary</h2>
      <p class="summary-text">${escapeHtml(data.summary)}</p>
      <div class="stats">
        <span>${data.summary_sentence_count} of ${data.original_sentence_count} sentences kept</span>
        <span>${data.compression_ratio}% shorter</span>
      </div>
    </div>
  `;
});

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}
