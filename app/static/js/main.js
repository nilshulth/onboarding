document.addEventListener('DOMContentLoaded', function() {
    const fileUpload = document.getElementById('fileUpload');
    const textInput = document.getElementById('textInput');
    const processBtn = document.getElementById('processBtn');
    const clearBtn = document.getElementById('clearBtn');
    const submitBtn = document.getElementById('submitBtn');
    const importText = document.getElementById('importText');
    const validationArea = document.getElementById('validationArea');

    // Lagra all extraherad text
    let extractedTexts = [];

    // Hantera filuppladdning
    fileUpload.addEventListener('change', function(e) {
        const files = Array.from(e.target.files);
        const formData = new FormData();
        
        files.forEach(file => {
            formData.append('files[]', file);
        });

        // Visa laddningsindikator
        importText.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"></div><p>Bearbetar filer...</p></div>';

        fetch('/upload', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCsrfToken()
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                // Lägg till extraherad text från varje fil
                data.results.forEach(result => {
                    extractedTexts.push({
                        source: result.filename,
                        text: result.text,
                        metadata: result.metadata
                    });
                });
                updateImportText();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showError('Ett fel uppstod vid filuppladdningen');
        });
    });

    // Hantera textinput
    let textTimeout;
    textInput.addEventListener('input', function(e) {
        clearTimeout(textTimeout);
        textTimeout = setTimeout(() => {
            const text = e.target.value.trim();
            if (text) {
                fetch('/text', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCsrfToken()
                    },
                    body: JSON.stringify({ text: text })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showError(data.error);
                    } else {
                        extractedTexts.push({
                            source: 'Inklistrad text',
                            text: data.text,
                            metadata: data.metadata
                        });
                        updateImportText();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showError('Ett fel uppstod vid textbearbetningen');
                });
            }
        }, 1000);
    });

    // Hantera databearbetning
    processBtn.addEventListener('click', function() {
        if (extractedTexts.length === 0) {
            showError('Ingen text att bearbeta');
            return;
        }

        // Visa laddningsindikator med mer information
        validationArea.innerHTML = `
            <div class="text-center">
                <div class="spinner-border" role="status"></div>
                <p class="mt-2">Bearbetar data...</p>
                <small class="text-muted">Detta kan ta upp till en minut</small>
                <div id="processingStatus" class="mt-2 text-start">
                    <p class="mb-1">⏳ Förbereder text för analys...</p>
                </div>
            </div>
        `;

        const statusElement = document.getElementById('processingStatus');
        
        fetch('/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({
                text: getAllText()
            })
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(data.error || 'Ett fel uppstod vid databearbetningen');
                });
            }
            return response.json();
        })
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                updateValidationArea(data);
                submitBtn.style.display = 'block';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showError(`Ett fel uppstod: ${error.message}`);
            // Återställ validationArea vid fel
            validationArea.innerHTML = '';
        });
    });

    // Hantera rensning av data
    clearBtn.addEventListener('click', function() {
        // Rensa all lagrad data
        extractedTexts = [];
        
        // Återställ UI
        fileUpload.value = '';
        textInput.value = '';
        importText.innerHTML = '';
        validationArea.innerHTML = '';
        submitBtn.style.display = 'none';
        
        // Visa bekräftelse
        showMessage('All data har rensats', 'success');
    });

    // Hjälpfunktioner
    function updateImportText() {
        const textParts = extractedTexts.map(item => 
            `=== ${item.source} ===\n${item.text}\n`
        );
        importText.innerHTML = `<pre>${textParts.join('\n')}</pre>`;
    }

    function getAllText() {
        return extractedTexts.map(item => item.text).join('\n\n');
    }

    function updateValidationArea(data) {
        const extractedData = data.data;
        let html = `
            <div class="card mb-4">
                <div class="card-header">
                    <h4>Extraherad Data</h4>
                </div>
                <div class="card-body">
                    <!-- Organisation -->
                    <div class="mb-4">
                        <h5>Organisation</h5>
                        <table class="table">
                            <tr>
                                <th>Namn</th>
                                <td>${extractedData.organization.name}</td>
                            </tr>
                            <tr>
                                <th>Adress</th>
                                <td>${extractedData.organization.address || '-'}</td>
                            </tr>
                            <tr>
                                <th>Telefon</th>
                                <td>${extractedData.organization.phone || '-'}</td>
                            </tr>
                            <tr>
                                <th>E-post</th>
                                <td>${extractedData.organization.email || '-'}</td>
                            </tr>
                            <tr>
                                <th>Org.nummer</th>
                                <td>${extractedData.organization.org_number || '-'}</td>
                            </tr>
                        </table>
                    </div>

                    <!-- Platser -->
                    <div class="mb-4">
                        <h5>Platser</h5>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Namn</th>
                                    <th>Beskrivning</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${extractedData.locations.map(loc => `
                                    <tr>
                                        <td>${loc.name}</td>
                                        <td>${loc.description || '-'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>

                    <!-- Användare -->
                    <div class="mb-4">
                        <h5>Användare</h5>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Namn</th>
                                    <th>E-post</th>
                                    <th>Telefon</th>
                                    <th>Titel</th>
                                    <th>Kommentar</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${extractedData.users.map(user => `
                                    <tr>
                                        <td>${user.first_name} ${user.last_name}</td>
                                        <td>${user.email}</td>
                                        <td>${user.phone || '-'}</td>
                                        <td>${user.title || '-'}</td>
                                        <td>${user.comment || '-'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>

                    <!-- Djur -->
                    <div class="mb-4">
                        <h5>Djur</h5>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Namn</th>
                                    <th>Typ</th>
                                    <th>Beskrivning</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${extractedData.animals.map(animal => `
                                    <tr>
                                        <td>${animal.name}</td>
                                        <td>${animal.type || '-'}</td>
                                        <td>${animal.description || '-'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>

                    <!-- Rättigheter -->
                    <div class="mb-4">
                        <h5>Rättigheter</h5>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Användare</th>
                                    <th>Typ</th>
                                    <th>Beskrivning</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${extractedData.permissions.map(perm => {
                                    const user = extractedData.users.find(u => u.id === perm.user_id);
                                    return `
                                        <tr>
                                            <td>${user ? `${user.first_name} ${user.last_name}` : perm.user_id}</td>
                                            <td>${perm.permission_type}</td>
                                            <td>${perm.description || '-'}</td>
                                        </tr>
                                    `;
                                }).join('')}
                            </tbody>
                        </table>
                    </div>

                    <!-- Djurkopplingar -->
                    <div class="mb-4">
                        <h5>Djurkopplingar</h5>
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Användare</th>
                                    <th>Djur</th>
                                    <th>Kopplingstyp</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${extractedData.animal_connections.map(conn => {
                                    const user = extractedData.users.find(u => u.id === conn.user_id);
                                    const animal = extractedData.animals.find(a => a.id === conn.animal_id);
                                    return `
                                        <tr>
                                            <td>${user ? `${user.first_name} ${user.last_name}` : conn.user_id}</td>
                                            <td>${animal ? animal.name : conn.animal_id}</td>
                                            <td>${conn.connection_type || '-'}</td>
                                        </tr>
                                    `;
                                }).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        `;
        validationArea.innerHTML = html;
    }

    function showError(message) {
        showMessage(message, 'danger');
    }

    function showMessage(message, type = 'danger') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        document.querySelector('.container-fluid').insertBefore(alertDiv, document.querySelector('.row'));
        
        // Ta bort meddelandet efter 5 sekunder
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    function getCsrfToken() {
        return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
    }
}); 