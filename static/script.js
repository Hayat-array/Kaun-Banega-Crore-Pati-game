// Frontend controller for KBC interactions.

(function () {
    let audioContext;
    let bgIntervalId = null;
    let bgAudio = null;
    let musicOn = false;

    function ensureAudioContext() {
        if (!audioContext) {
            audioContext = new (window.AudioContext || window.webkitAudioContext)();
        }
    }

    function playBeep(type) {
        try {
            ensureAudioContext();
            const osc = audioContext.createOscillator();
            const gain = audioContext.createGain();

            osc.type = type === "correct" ? "triangle" : "sawtooth";
            osc.frequency.value = type === "correct" ? 760 : 260;

            gain.gain.setValueAtTime(0.0001, audioContext.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.12, audioContext.currentTime + 0.02);
            gain.gain.exponentialRampToValueAtTime(0.0001, audioContext.currentTime + 0.28);

            osc.connect(gain);
            gain.connect(audioContext.destination);
            osc.start();
            osc.stop(audioContext.currentTime + 0.3);
        } catch (error) {
            console.warn("Audio not available:", error);
        }
    }

    function startBackgroundTone() {
        if (bgIntervalId) {
            return;
        }

        bgIntervalId = setInterval(() => {
            try {
                ensureAudioContext();
                const osc = audioContext.createOscillator();
                const gain = audioContext.createGain();
                osc.type = "sine";
                osc.frequency.value = 160;
                gain.gain.value = 0.012;

                osc.connect(gain);
                gain.connect(audioContext.destination);
                osc.start();
                osc.stop(audioContext.currentTime + 0.22);
            } catch (error) {
                console.warn("Background tone not available:", error);
            }
        }, 900);
    }

    function stopBackgroundTone() {
        if (bgIntervalId) {
            clearInterval(bgIntervalId);
            bgIntervalId = null;
        }
    }

    function getBackgroundAudio() {
        if (!bgAudio) {
            bgAudio = new Audio("/static/sounds/kbc_break.mp3");
            bgAudio.loop = true;
            bgAudio.volume = 0.35;
        }
        return bgAudio;
    }

    async function startBackgroundMusic() {
        const audio = getBackgroundAudio();
        try {
            await audio.play();
            stopBackgroundTone();
        } catch (error) {
            // If browser blocks media playback, fallback to generated tone.
            console.warn("MP3 playback blocked, using fallback tone:", error);
            startBackgroundTone();
        }
    }

    function stopBackgroundMusic() {
        if (bgAudio) {
            bgAudio.pause();
            bgAudio.currentTime = 0;
        }
        stopBackgroundTone();
    }

    function wireMusicToggle() {
        const musicToggle = document.getElementById("musicToggle");
        if (!musicToggle) {
            return;
        }

        musicToggle.addEventListener("click", () => {
            musicOn = !musicOn;
            if (musicOn) {
                startBackgroundMusic();
                musicToggle.textContent = "Music: On";
            } else {
                stopBackgroundMusic();
                musicToggle.textContent = "Music: Off";
            }
        });
    }

    function randomInt(min, max) {
        return Math.floor(Math.random() * (max - min + 1)) + min;
    }

    function buildAudiencePoll(correctIndex) {
        const percentages = [0, 0, 0, 0];
        percentages[correctIndex] = randomInt(45, 70);
        let remaining = 100 - percentages[correctIndex];

        const otherIndices = [0, 1, 2, 3].filter((idx) => idx !== correctIndex);
        for (let i = 0; i < otherIndices.length; i += 1) {
            if (i === otherIndices.length - 1) {
                percentages[otherIndices[i]] = remaining;
            } else {
                const minReserve = (otherIndices.length - i - 1) * 5;
                const value = randomInt(5, Math.max(6, remaining - minReserve));
                percentages[otherIndices[i]] = value;
                remaining -= value;
            }
        }

        return percentages;
    }

    function createPollBars(percentages) {
        const labels = ["A", "B", "C", "D"];
        const pollBars = document.getElementById("pollBars");
        if (!pollBars) {
            return;
        }

        pollBars.innerHTML = "";
        percentages.forEach((value, index) => {
            const row = document.createElement("div");
            row.className = "poll-bar-row";
            row.innerHTML = `
                <div class="poll-label"><span>Option ${labels[index]}</span><span>${value}%</span></div>
                <div class="poll-track"><div class="poll-fill" style="width:${value}%"></div></div>
            `;
            pollBars.appendChild(row);
        });
    }

    function wireQuizPage() {
        const quizRoot = document.getElementById("quizRoot");
        if (!quizRoot) {
            return;
        }

        const optionButtons = Array.from(document.querySelectorAll(".option-btn"));
        const nextBtn = document.getElementById("nextBtn");
        const quitBtn = document.getElementById("quitBtn");
        const feedback = document.getElementById("feedbackText");
        const timerValue = document.getElementById("timerValue");
        const fiftyBtn = document.getElementById("fiftyBtn");
        const audienceBtn = document.getElementById("audienceBtn");
        const pollPanel = document.getElementById("pollPanel");

        const correctIndex = Number(quizRoot.dataset.correctIndex);
        const hasTimer = quizRoot.dataset.hasTimer === "1";
        const timerSeconds = Number(quizRoot.dataset.timer || 0);

        let selectedIndex = null;
        let submitted = false;
        let timerId = null;
        let timeLeft = timerSeconds;

        function showFeedback(message, type) {
            feedback.textContent = message;
            feedback.classList.remove("success", "error");
            if (type) {
                feedback.classList.add(type);
            }
        }

        function stopTimer() {
            if (timerId) {
                clearInterval(timerId);
                timerId = null;
            }
        }

        function disableAllInputs() {
            optionButtons.forEach((button) => {
                button.disabled = true;
            });
            nextBtn.disabled = true;
            quitBtn.disabled = true;
            fiftyBtn.disabled = true;
            audienceBtn.disabled = true;
        }

        function markAnswerColors(isCorrect, selected, correct) {
            optionButtons.forEach((button) => {
                const idx = Number(button.dataset.index);
                if (idx === correct) {
                    button.classList.add("correct");
                }
                if (!isCorrect && selected !== null && idx === selected) {
                    button.classList.add("wrong");
                }
            });
        }

        async function submitAnswer(timeoutTriggered) {
            if (submitted) {
                return;
            }

            if (selectedIndex === null && !timeoutTriggered) {
                showFeedback("Please select one option before locking your answer.", "error");
                return;
            }

            submitted = true;
            stopTimer();

            const formData = new FormData();
            if (selectedIndex !== null) {
                formData.append("selected_option", String(selectedIndex));
            }
            if (timeoutTriggered) {
                formData.append("timeout", "1");
            }

            try {
                const response = await fetch("/answer", {
                    method: "POST",
                    body: formData,
                });
                const data = await response.json();

                disableAllInputs();
                markAnswerColors(data.is_correct, selectedIndex, data.correct_index);

                if (data.is_correct) {
                    showFeedback(`Correct! Winnings now: Rs. ${data.winnings}`, "success");
                    playBeep("correct");

                    setTimeout(() => {
                        window.location.href = data.next_url;
                    }, 1500);
                    return;
                }

                if (timeoutTriggered || selectedIndex === null) {
                    showFeedback(
                        `Time is over. Correct answer: ${["A", "B", "C", "D"][data.correct_index]} - ${data.correct_text}`,
                        "error"
                    );
                } else {
                    showFeedback(
                        `Wrong answer. Correct: ${["A", "B", "C", "D"][data.correct_index]} - ${data.correct_text}`,
                        "error"
                    );
                }
                playBeep("wrong");

                // Wrong answer or timeout always ends the game.
                setTimeout(() => {
                    window.location.href = data.next_url;
                }, 2200);
            } catch (error) {
                submitted = false;
                showFeedback("Network issue. Please try locking the answer again.", "error");
                console.error(error);
            }
        }

        async function quitGame() {
            if (submitted) {
                return;
            }

            stopTimer();
            disableAllInputs();
            showFeedback("Quitting game...", "success");

            try {
                const response = await fetch("/quit", { method: "POST" });
                const data = await response.json();
                window.location.href = data.next_url;
            } catch (error) {
                showFeedback("Could not quit right now. Please try again.", "error");
                console.error(error);
            }
        }

        function startTimer() {
            if (!hasTimer) {
                return;
            }

            timerValue.textContent = String(timeLeft);
            timerId = setInterval(() => {
                timeLeft -= 1;
                timerValue.textContent = String(Math.max(0, timeLeft));

                if (timeLeft <= 0) {
                    submitAnswer(true);
                }
            }, 1000);
        }

        optionButtons.forEach((button) => {
            button.addEventListener("click", () => {
                if (submitted || button.disabled || button.classList.contains("hidden")) {
                    return;
                }

                optionButtons.forEach((b) => b.classList.remove("selected"));
                button.classList.add("selected");
                selectedIndex = Number(button.dataset.index);
                showFeedback("Answer selected. Click Lock Answer to submit.", "success");
            });
        });

        nextBtn.addEventListener("click", () => submitAnswer(false));
        quitBtn.addEventListener("click", quitGame);

        fiftyBtn.addEventListener("click", async () => {
            if (fiftyBtn.disabled || submitted || selectedIndex !== null) {
                return;
            }

            try {
                const formData = new FormData();
                formData.append("lifeline", "fifty_fifty");

                const response = await fetch("/use_lifeline", {
                    method: "POST",
                    body: formData,
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    showFeedback(errorData.message || "Cannot use 50-50 now.", "error");
                    return;
                }

                const wrongButtons = optionButtons.filter((button) => Number(button.dataset.index) !== correctIndex);
                const shuffled = wrongButtons.sort(() => Math.random() - 0.5);

                shuffled.slice(0, 2).forEach((button) => {
                    button.classList.add("hidden");
                    button.disabled = true;
                });

                fiftyBtn.disabled = true;
                showFeedback("50-50 used. Two wrong options removed.", "success");
            } catch (error) {
                showFeedback("Could not apply 50-50 lifeline.", "error");
                console.error(error);
            }
        });

        audienceBtn.addEventListener("click", async () => {
            if (audienceBtn.disabled || submitted) {
                return;
            }

            try {
                const formData = new FormData();
                formData.append("lifeline", "audience_poll");

                const response = await fetch("/use_lifeline", {
                    method: "POST",
                    body: formData,
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    showFeedback(errorData.message || "Cannot show audience poll now.", "error");
                    return;
                }

                createPollBars(buildAudiencePoll(correctIndex));
                pollPanel.classList.remove("hidden");
                audienceBtn.disabled = true;
                showFeedback("Audience poll shown.", "success");
            } catch (error) {
                showFeedback("Could not load audience poll.", "error");
                console.error(error);
            }
        });

        startTimer();
    }

    wireMusicToggle();
    wireQuizPage();
})();
