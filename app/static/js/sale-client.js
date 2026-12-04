const saleForm = document.getElementById('new-sale-form');
const searchInput = document.getElementById('venta_cliente');
const suggestions = document.getElementById('client-suggestions');
const registerButton = document.getElementById('client-register-button');
const selectedClient = document.getElementById('selected-client');
const status = document.getElementById('client-lookup-status');
const dialog = document.getElementById('sale-client-dialog');
const clientForm = document.getElementById('sale-client-form');
const clients = new Map(JSON.parse(document.getElementById('sale-clients').textContent)
  .map(client => [client.id, client]));

let activeOption = -1;

function closeSuggestions() {
  suggestions.hidden = true;
  suggestions.replaceChildren();
  searchInput.setAttribute('aria-expanded', 'false');
  searchInput.removeAttribute('aria-activedescendant');
  activeOption = -1;
}

function clearSelection() {
  closeSuggestions();
  selectedClient.value = '';
  status.textContent = '';
  registerButton.hidden = true;
  searchInput.removeAttribute('aria-invalid');
}

function clientName(client) {
  return [client.nombres_c, client.apellidos_c].filter(Boolean).join(' ');
}

function selectClient(client) {
  closeSuggestions();
  searchInput.value = client.id;
  selectedClient.value = client.id;
  registerButton.hidden = true;
  status.textContent = `Cliente seleccionado: ${clientName(client) || `cédula ${client.id}`}.`;
}

function showSuggestions(matches) {
  for (const client of matches) {
    const option = document.createElement('li');
    option.id = `client-option-${client.id}`;
    option.className = 'list-group-item';
    option.setAttribute('role', 'option');
    option.setAttribute('aria-selected', 'false');
    option.textContent = [client.id, clientName(client)].filter(Boolean).join(' · ');
    option.addEventListener('mousedown', event => event.preventDefault());
    option.addEventListener('click', () => {
      selectClient(client);
      searchInput.focus();
    });
    suggestions.append(option);
  }
  suggestions.hidden = false;
  searchInput.setAttribute('aria-expanded', 'true');
}

function searchClient() {
  clearSelection();
  const value = searchInput.value.trim();
  if (!value) return;

  const id = Number(value);
  if (!/^\d{1,10}$/.test(value) || id < 1 || id > 2147483647) {
    searchInput.setAttribute('aria-invalid', 'true');
    status.textContent = 'Ingresa una cédula numérica válida.';
    return;
  }

  const client = clients.get(id);
  if (client) {
    selectClient(client);
    return;
  }

  const matches = [...clients.values()].filter(client => String(client.id).startsWith(String(id)));
  if (matches.length) {
    showSuggestions(matches);
    return;
  }

  status.textContent = 'No encontramos un cliente con esa cédula.';
  registerButton.hidden = false;
}

searchInput.addEventListener('input', searchClient);
searchInput.addEventListener('focus', () => {
  if (!selectedClient.value) searchClient();
});
searchInput.addEventListener('blur', closeSuggestions);
searchInput.addEventListener('keydown', event => {
  if (event.isComposing) return;

  if (event.key === 'Enter') {
    event.preventDefault();
    suggestions.children[activeOption]?.click();
  } else if (event.key === 'Escape' && !suggestions.hidden) {
    event.preventDefault();
    closeSuggestions();
  } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    if (suggestions.hidden && !selectedClient.value) searchClient();
    const options = suggestions.children;
    if (!options.length) return;

    event.preventDefault();
    options[activeOption]?.setAttribute('aria-selected', 'false');
    if (event.key === 'ArrowDown') {
      activeOption = (activeOption + 1) % options.length;
    } else {
      activeOption = activeOption <= 0 ? options.length - 1 : activeOption - 1;
    }
    const option = options[activeOption];
    option.setAttribute('aria-selected', 'true');
    searchInput.setAttribute('aria-activedescendant', option.id);
    option.scrollIntoView({ block: 'nearest' });
  }
});
saleForm.addEventListener('reset', clearSelection);

const dialogError = document.getElementById('sale-client-error');
const submitButton = clientForm.querySelector('button[value="confirmar"]');

function clearDialogErrors() {
  dialogError.hidden = true;
  for (const field of clientForm.querySelectorAll('[aria-invalid]')) {
    field.removeAttribute('aria-invalid');
    field.removeAttribute('aria-describedby');
  }
  for (const message of clientForm.querySelectorAll('.cam-field-error')) {
    message.hidden = true;
    message.textContent = '';
  }
}

function showDialogErrors(errors) {
  let first = null;
  for (const [name, messages] of Object.entries(errors)) {
    const field = clientForm.elements[name];
    const message = document.getElementById(`${name}-error`);
    if (!field || !message) {
      dialogError.querySelector('span').textContent = messages.join(' ');
      dialogError.hidden = false;
      continue;
    }
    message.textContent = messages.join(' ');
    message.hidden = false;
    field.setAttribute('aria-invalid', 'true');
    field.setAttribute('aria-describedby', message.id);
    first = first || field;
  }
  (first && !first.readOnly ? first : clientForm.elements.nombres_c).focus();
}

function showDialogFailure(text) {
  dialogError.querySelector('span').textContent = text;
  dialogError.hidden = false;
}

registerButton.addEventListener('click', () => {
  clientForm.reset();
  clearDialogErrors();
  clientForm.elements.cedula.value = Number(searchInput.value.trim());
  dialog.showModal();
  clientForm.elements.nombres_c.focus();
});

clientForm.addEventListener('submit', async event => {
  if (event.submitter?.value === 'cancelar') return;

  event.preventDefault();
  clearDialogErrors();
  submitButton.disabled = true;
  try {
    const response = await fetch(clientForm.dataset.url, {
      method: 'POST',
      body: new FormData(clientForm),
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
      credentials: 'same-origin',
    });
    const type = response.headers.get('Content-Type') || '';
    if (!type.includes('application/json')) {
      showDialogFailure('No se pudo registrar el cliente. Verifica que tu sesión siga activa.');
      return;
    }
    const data = await response.json();
    if (!response.ok) {
      showDialogErrors(data.errores || {});
      return;
    }
    clients.set(data.cliente.id, data.cliente);
    selectClient(data.cliente);
    status.textContent = `Cliente registrado y seleccionado: ${clientName(data.cliente)}.`;
    dialog.close();
    searchInput.focus();
  } catch (error) {
    showDialogFailure('No se pudo conectar con el servidor. Intenta de nuevo.');
  } finally {
    submitButton.disabled = false;
  }
});
