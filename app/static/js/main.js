document.addEventListener('DOMContentLoaded', function() {
    const fileUpload = document.getElementById('fileUpload');
    const textInput = document.getElementById('textInput');
    const processBtn = document.getElementById('processBtn');
    const submitBtn = document.getElementById('submitBtn');
    const importText = document.getElementById('importText');
    const validationArea = document.getElementById('validationArea');

    // Hantera filuppladdning
    fileUpload.addEventListener('change', function(e) {
        const files = Array.from(e.target.files);
        const formData = new FormData();
        
        files.forEach(file => {
            formData.append('files[]', file);
        });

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
                alert(data.error);
            } else {
                updateImportText(data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Ett fel uppstod vid filuppladdningen');
        });
    });

    // Hantera textinput
    let textTimeout;
    textInput.addEventListener('input', function(e) {
        clearTimeout(textTimeout);
        textTimeout = setTimeout(() => {
            const text = e.target.value;
            if (text.trim()) {
                updateImportText(text);
            }
        }, 500);
    });

    // Hantera databearbetning
    processBtn.addEventListener('click', function() {
        fetch('/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({
                text: importText.textContent
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                updateValidationArea(data);
                submitBtn.style.display = 'block';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Ett fel uppstod vid databearbetningen');
        });
    });

    // Hjälpfunktioner
    function updateImportText(text) {
        importText.textContent = text;
    }

    function updateValidationArea(data) {
        // TODO: Implementera validering i fas 4
        validationArea.innerHTML = '<p>Data mottagen för validering</p>';
    }

    function getCsrfToken() {
        return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
    }
}); 