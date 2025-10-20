document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("fileInput");
    const preview = document.getElementById("preview");
    const resultBox = document.getElementById("result");
    const uploadForm = document.getElementById("uploadForm");

    fileInput.addEventListener("change", () => {
        preview.innerHTML = "";
        const file = fileInput.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                const img = document.createElement("img");
                img.src = e.target.result;
                preview.appendChild(img);
            };
            reader.readAsDataURL(file);
        }
    });

    uploadForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!fileInput.files.length) {
            resultBox.style.display = "block";
            resultBox.className = "result-box result-invalid";
            resultBox.innerHTML = `❌ Error: Please select a file.`;
            return;
        }

        const formData = new FormData();
        formData.append("file", fileInput.files[0]);
        resultBox.style.display = "block";
        resultBox.className = "result-box";
        resultBox.innerHTML = "⏳ Analyzing with AI and OCR...";

        try {
            const response = await fetch("/check", { method: "POST", body: formData });
            const result = await response.json();
            
            let reportHTML = '';
            
            if (result.error) {
                reportHTML = `❌ Error: ${result.error}`;
                resultBox.className = "result-box result-invalid";
            } else {
                // --- Part 1: Display the AI Visual Check Result ---
                if (result.visual_check_passed) {
                    const confidencePercent = (result.confidence * 100).toFixed(2);
                    reportHTML += `<div>✅ <b>Visual Check:</b> Document detected as Aadhaar with ${confidencePercent}% confidence.</div><hr>`;
                } else {
                    reportHTML += `<div>❌ <b>Visual Check:</b> Document could not be identified as an Aadhaar card.</div><hr>`;
                }

                // --- Part 2: Display the Extracted User Details from OCR ---
                const details = result.details;
                reportHTML += `<div class="details-header" style="text-align: left; font-weight: bold; margin-bottom: 5px;">Extracted Details:</div>`;
                reportHTML += `<div style="text-align: left;">- <b>Name:</b> ${details.name || '<i>Not found</i>'}</div>`;
                reportHTML += `<div style="text-align: left;">- <b>DOB:</b> ${details.dob || '<i>Not found</i>'}</div>`;
                reportHTML += `<div style="text-align: left;">- <b>Gender:</b> ${details.gender || '<i>Not found</i>'}</div>`;

                // --- Part 3: Display the Aadhaar Number and its Validity ---
                if (details.aadhaar_number) {
                    if (result.valid_checksum) {
                        reportHTML += `<div style="text-align: left;">- <b>Aadhaar #:</b> ${details.aadhaar_number} (✅ Valid Checksum)</div>`;
                    } else {
                        reportHTML += `<div style="text-align: left;">- <b>Aadhaar #:</b> ${details.aadhaar_number} (⚠️ Invalid Checksum)</div>`;
                    }
                } else {
                     reportHTML += `<div style="text-align: left;">- <b>Aadhaar #:</b> <i>Not found</i></div>`;
                }

                // --- Part 4: Set the final overall status color ---
                if (result.visual_check_passed && result.valid_checksum) {
                    resultBox.className = "result-box result-valid";
                } else {
                    resultBox.className = "result-box result-invalid";
                }
            }
            
            resultBox.innerHTML = reportHTML;

        } catch (err) {
            console.error(err);
            resultBox.className = "result-box result-invalid";
            resultBox.innerHTML = "❌ Server error. Check the console.";
        }
    });
});