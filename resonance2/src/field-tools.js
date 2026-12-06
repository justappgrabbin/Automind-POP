const form = document.querySelector('#fieldForm');
const output = document.querySelector('#fieldResult');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = form.querySelector('button');
  button.disabled = true;
  output.textContent = 'Calculating…';
  try {
    const response = await fetch('/api/field/mission', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({
        capability: document.querySelector('#fieldCapability').value,
        input: JSON.parse(document.querySelector('#fieldInput').value),
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Field tool failed.');
    output.textContent = JSON.stringify(data.result, null, 2);
  } catch (error) {
    output.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
