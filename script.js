// StegnoSpeech Client-Side Logic

document.addEventListener('DOMContentLoaded', () => {
    const API_BASE = "http://127.0.0.1:8000/api"; // Keep for potential hybrid or reference

    const encodeBtn = document.getElementById('encode-btn');
    const decodeBtn = document.getElementById('decode-btn');
    const encodeSection = document.getElementById('encode-section');
    const decodeSection = document.getElementById('decode-section');

    // --- TAB SWITCHING ---
    encodeBtn.addEventListener('click', () => {
        encodeSection.classList.remove('hidden');
        decodeSection.classList.add('hidden');
        encodeBtn.classList.add('bg-white', 'dark:bg-primary', 'shadow-sm', 'text-primary', 'dark:text-white');
        encodeBtn.classList.remove('text-[#616f89]', 'dark:text-gray-400');
        decodeBtn.classList.remove('bg-white', 'dark:bg-primary', 'shadow-sm', 'text-primary', 'dark:text-white');
        decodeBtn.classList.add('text-[#616f89]', 'dark:text-gray-400');
    });

    decodeBtn.addEventListener('click', () => {
        decodeSection.classList.remove('hidden');
        encodeSection.classList.add('hidden');
        decodeBtn.classList.add('bg-white', 'dark:bg-primary', 'shadow-sm', 'text-primary', 'dark:text-white');
        decodeBtn.classList.remove('text-[#616f89]', 'dark:text-gray-400');
        encodeBtn.classList.remove('bg-white', 'dark:bg-primary', 'shadow-sm', 'text-primary', 'dark:text-white');
        encodeBtn.classList.add('text-[#616f89]', 'dark:text-gray-400');
    });

    // --- ENCODE LOGIC (Pure Client-Side) ---
    const encodeImageInput = document.getElementById('encode-image-input');
    const uploadEncodeButton = document.getElementById('upload-encode-button');
    const encodeImagePreviewContainer = document.getElementById('encode-preview-container');
    const encodeMessageInput = document.getElementById('encode-message-input');
    const startEncodeButton = document.getElementById('start-encode-button');
    const downloadContainer = document.getElementById('download-container');
    const downloadLink = document.getElementById('download-link');

    let originalImageData = null;

    uploadEncodeButton.addEventListener('click', () => encodeImageInput.click());

    encodeImageInput.addEventListener('change', (event) => {
        const file = event.target.files[0];
        if (file) {
            if (!file.type.startsWith('image/')) {
                return alert("Please upload a valid image file.");
            }
            const reader = new FileReader();
            reader.onload = (e) => {
                encodeImagePreviewContainer.innerHTML = `
                    <img src="${e.target.result}" class="w-full h-full object-contain rounded-[40px]" id="preview-img" />
                    <p class="text-xs font-medium text-[#616f89] dark:text-gray-400 mt-2">${file.name}</p>
                `;
                originalImageData = e.target.result;
                downloadContainer.classList.add('hidden');
            };
            reader.readAsDataURL(file);
        }
    });

    startEncodeButton.addEventListener('click', () => {
        const file = encodeImageInput.files[0];
        const message = encodeMessageInput.value.trim();

        if (!file || !originalImageData) return alert("Please upload an image first.");
        if (!message) return alert("Please enter a message to hide.");

        startEncodeButton.disabled = true;
        startEncodeButton.innerHTML = 'ENCODING...';

        const img = new Image();
        img.onload = () => {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            canvas.width = img.width;
            canvas.height = img.height;
            ctx.drawImage(img, 0, 0);

            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            const data = imageData.data;

            // Convert message to bits
            const encoder = new TextEncoder();
            const messageBytes = encoder.encode(message + "#END#");
            const bits = [];
            for (let byte of messageBytes) {
                for (let i = 7; i >= 0; i--) {
                    bits.push((byte >> i) & 1);
                }
            }

            if (bits.length > data.length / 4 * 3) {
                alert("Message is too long for this image.");
                startEncodeButton.disabled = false;
                startEncodeButton.innerHTML = 'ENCODE';
                return;
            }

            // Encode bits into LSB of RGB channels (skipping Alpha)
            let bitIdx = 0;
            for (let i = 0; i < data.length && bitIdx < bits.length; i++) {
                if ((i + 1) % 4 === 0) continue; // Skip Alpha channel
                data[i] = (data[i] & 254) | bits[bitIdx];
                bitIdx++;
            }

            ctx.putImageData(imageData, 0, 0);
            const encodedUrl = canvas.toDataURL("image/png");

            // Success
            alert("Message encoded successfully!");
            downloadContainer.classList.remove('hidden');

            // Setup download
            downloadLink.onclick = () => {
                if (window.Android && window.Android.downloadImage) {
                    window.Android.downloadImage(encodedUrl);
                } else {
                    const link = document.createElement('a');
                    link.href = encodedUrl;
                    link.download = 'encoded_stego.png';
                    link.click();
                }
            };

            // Auto-trigger download
            downloadLink.click();

            startEncodeButton.disabled = false;
            startEncodeButton.innerHTML = '<span class="truncate uppercase">encode</span><span class="material-symbols-outlined ml-2 text-xl opacity-70">lock</span>';
        };
        img.src = originalImageData;
    });

    // --- DECODE LOGIC (Pure Client-Side) ---
    const decodeImageInput = document.getElementById('decode-image-input');
    const uploadDecodeButton = document.getElementById('upload-decode-button');
    const decodeImagePreviewContainer = document.getElementById('decode-preview-container');
    const startDecodeButton = document.getElementById('start-decode-button');
    const decodedMessageText = document.getElementById('decoded-message-text');
    const ttsSection = document.getElementById('tts-section');
    const playTtsButton = document.getElementById('play-tts-button');
    const waveformBars = document.querySelectorAll('.waveform-bar');

    let decodeImageData = null;
    let currentDecodedMessage = "";

    uploadDecodeButton.addEventListener('click', () => decodeImageInput.click());

    decodeImageInput.addEventListener('change', (event) => {
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                decodeImagePreviewContainer.innerHTML = `
                    <img src="${e.target.result}" class="w-full h-full object-contain rounded-xl" />
                    <p class="text-xs font-medium text-[#616f89] dark:text-gray-400 mt-2">${file.name}</p>
                `;
                decodeImageData = e.target.result;
                decodedMessageText.innerText = "....";
                ttsSection.classList.add('hidden');
            };
            reader.readAsDataURL(file);
        }
    });

    startDecodeButton.addEventListener('click', () => {
        if (!decodeImageData) return alert("Please upload an image to decode.");

        startDecodeButton.disabled = true;
        startDecodeButton.innerText = "REVEALING...";

        const img = new Image();
        img.onload = () => {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            canvas.width = img.width;
            canvas.height = img.height;
            ctx.drawImage(img, 0, 0);

            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            const data = imageData.data;

            const bits = [];
            for (let i = 0; i < data.length; i++) {
                if ((i + 1) % 4 === 0) continue; // Skip Alpha
                bits.push(data[i] & 1);
            }

            const bytes = [];
            for (let i = 0; i < bits.length; i += 8) {
                let byte = 0;
                for (let j = 0; j < 8; j++) {
                    byte = (byte << 1) | bits[i + j];
                }
                bytes.push(byte);
            }

            const decoder = new TextDecoder();
            const fullText = decoder.decode(new Uint8Array(bytes));
            const delimiter = "#END#";
            const endIdx = fullText.indexOf(delimiter);

            if (endIdx !== -1) {
                currentDecodedMessage = fullText.substring(0, endIdx);
                decodedMessageText.innerText = currentDecodedMessage;
                ttsSection.classList.remove('hidden');
            } else {
                decodedMessageText.innerText = "No message hidden.";
                ttsSection.classList.add('hidden');
            }

            startDecodeButton.disabled = false;
            startDecodeButton.innerText = "Reveal Message";
        };
        img.src = decodeImageData;
    });

    // --- TTS LOGIC (SpeechSynthesis) ---
    let synth = window.speechSynthesis;
    let isSpeaking = false;

    playTtsButton.addEventListener('click', () => {
        if (!currentDecodedMessage) return;

        if (isSpeaking) {
            synth.cancel();
            stopAnimation();
            return;
        }

        const utterance = new SpeechSynthesisUtterance(currentDecodedMessage);

        utterance.onstart = () => {
            isSpeaking = true;
            playTtsButton.innerHTML = '<span class="material-symbols-outlined text-4xl fill-1">stop</span>';
            startAnimation();
        };

        utterance.onend = () => {
            isSpeaking = false;
            playTtsButton.innerHTML = '<span class="material-symbols-outlined text-4xl fill-1">play_arrow</span>';
            stopAnimation();
        };

        synth.speak(utterance);
    });

    function startAnimation() {
        waveformBars.forEach(bar => {
            bar.style.animation = `bounce ${0.4 + Math.random() * 0.4}s infinite alternate`;
        });
    }

    function stopAnimation() {
        waveformBars.forEach(bar => {
            bar.style.animation = 'none';
        });
        isSpeaking = false;
        playTtsButton.innerHTML = '<span class="material-symbols-outlined text-4xl fill-1">play_arrow</span>';
    }
});
