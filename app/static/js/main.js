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

        // Visa laddningsindikator
        validationArea.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"></div><p>Bearbetar data...</p></div>';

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
        .then(response => response.json())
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
            showError('Ett fel uppstod vid databearbetningen');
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
        // TODO: Implementera validering i fas 4
        validationArea.innerHTML = `
            <div class="alert alert-info">
                <h4>Data mottagen för validering</h4>
                <p>Implementering av validering kommer i fas 4</p>
            </div>
        `;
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