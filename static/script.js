/* ══════════════════════════════════════════════════════
   CardioScan AI — Interactive Script
   Backend: POST /predict → { prediction: string }
   ══════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {

    // ══════════════════════════════════════════════
    // 1. PARTICLE SYSTEM (teal palette)
    // ══════════════════════════════════════════════
    const canvas = document.getElementById('particles-canvas');
    const ctx    = canvas.getContext('2d');
    const PARTICLE_COUNT  = 55;
    const CONNECTION_DIST = 110;
    let particles = [];

    function resizeCanvas() {
        canvas.width  = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    class Particle {
        constructor() { this.reset(); }
        reset() {
            this.x  = Math.random() * canvas.width;
            this.y  = Math.random() * canvas.height;
            this.vx = (Math.random() - 0.5) * 0.3;
            this.vy = (Math.random() - 0.5) * 0.3;
            this.r  = Math.random() * 1.4 + 0.4;
            this.o  = Math.random() * 0.35 + 0.08;
        }
        update() {
            this.x += this.vx;
            this.y += this.vy;
            if (this.x < 0 || this.x > canvas.width)  this.vx *= -1;
            if (this.y < 0 || this.y > canvas.height)  this.vy *= -1;
        }
        draw() {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(0, 212, 170, ${this.o})`;
            ctx.fill();
        }
    }

    for (let i = 0; i < PARTICLE_COUNT; i++) particles.push(new Particle());

    function drawConnections() {
        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx   = particles[i].x - particles[j].x;
                const dy   = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < CONNECTION_DIST) {
                    const alpha = (1 - dist / CONNECTION_DIST) * 0.1;
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(0, 212, 170, ${alpha})`;
                    ctx.lineWidth = 0.5;
                    ctx.stroke();
                }
            }
        }
    }

    (function animateParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        particles.forEach(p => { p.update(); p.draw(); });
        drawConnections();
        requestAnimationFrame(animateParticles);
    })();


    // ══════════════════════════════════════════════
    // 2. TOOLTIP SYSTEM
    // ══════════════════════════════════════════════
    const tooltip = document.getElementById('global-tooltip');

    document.querySelectorAll('.tip-icon[data-tip]').forEach(el => {
        el.addEventListener('mouseenter', (e) => {
            tooltip.textContent = el.dataset.tip;
            tooltip.classList.remove('hidden');
        });
        el.addEventListener('mousemove', (e) => {
            tooltip.style.left = (e.clientX + 12) + 'px';
            tooltip.style.top  = (e.clientY - 4) + 'px';
        });
        el.addEventListener('mouseleave', () => {
            tooltip.classList.add('hidden');
        });
    });


    // ══════════════════════════════════════════════
    // 3. CUSTOM SELECT DROPDOWNS
    // ══════════════════════════════════════════════
    const customSelects = document.querySelectorAll('.custom-select');

    customSelects.forEach(sel => {
        const trigger    = sel.querySelector('.select-trigger');
        const options    = sel.querySelectorAll('.select-options li');
        const group      = sel.closest('.field-group');
        const valueText  = sel.querySelector('.select-value-text');
        const hiddenInput = sel.parentElement.querySelector('input[type="hidden"]');

        trigger.addEventListener('click', (e) => {
            e.stopPropagation();
            closeAllSelects(sel);
            group.classList.toggle('is-open');
        });

        trigger.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                e.stopPropagation();
                closeAllSelects(sel);
                group.classList.toggle('is-open');
            }
            if (e.key === 'Escape') group.classList.remove('is-open');
            if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
                e.preventDefault();
                if (!group.classList.contains('is-open')) group.classList.add('is-open');
                navigateOptions(sel, e.key === 'ArrowDown' ? 1 : -1);
            }
        });

        options.forEach(opt => {
            opt.addEventListener('click', (e) => {
                e.stopPropagation();
                selectOption(sel, opt);
            });
        });
    });

    function selectOption(sel, opt) {
        const group       = sel.closest('.field-group');
        const hiddenInput = sel.parentElement.querySelector('input[type="hidden"]');
        const valueText   = sel.querySelector('.select-value-text');
        const opts        = sel.querySelectorAll('.select-options li');

        opts.forEach(o => o.classList.remove('selected', 'highlight'));
        opt.classList.add('selected');

        valueText.textContent = opt.textContent.replace('✓', '').trim();
        hiddenInput.value = opt.dataset.value;

        group.classList.add('has-value');
        group.classList.remove('is-open', 'has-error');

        updateCompletionRing();
    }

    function navigateOptions(sel, dir) {
        const opts = [...sel.querySelectorAll('.select-options li')];
        let idx = opts.findIndex(o => o.classList.contains('highlight'));
        if (idx === -1) idx = opts.findIndex(o => o.classList.contains('selected'));
        opts.forEach(o => o.classList.remove('highlight'));
        let next = idx + dir;
        if (next < 0) next = opts.length - 1;
        if (next >= opts.length) next = 0;
        opts[next].classList.add('highlight');
        opts[next].scrollIntoView({ block: 'nearest' });
        selectOption(sel, opts[next]);
    }

    function closeAllSelects(exceptSel) {
        customSelects.forEach(s => {
            if (s !== exceptSel) {
                s.closest('.field-group').classList.remove('is-open');
            }
        });
    }

    document.addEventListener('click', () => {
        document.querySelectorAll('.field-group.is-open').forEach(g => {
            g.classList.remove('is-open');
        });
    });


    // ══════════════════════════════════════════════
    // 4. COMPLETION RING
    // ══════════════════════════════════════════════
    const ringFill    = document.getElementById('ring-fill');
    const completionPct = document.getElementById('completion-pct');
    const RING_CIRC   = 2 * Math.PI * 18; // ≈ 113.1

    function updateCompletionRing() {
        const allInputs   = document.querySelectorAll('#prediction-form input[name]');
        const filled      = [...allInputs].filter(i => i.value !== '' && i.value !== null);
        const pct         = filled.length / allInputs.length;
        const offset      = RING_CIRC * (1 - pct);
        ringFill.style.strokeDashoffset = offset;
        completionPct.textContent = Math.round(pct * 100) + '%';
    }

    // Track number input changes too
    document.querySelectorAll('#prediction-form input[type="number"]').forEach(inp => {
        inp.addEventListener('input', () => {
            inp.closest('.field-group')?.classList.remove('has-error');
            updateCompletionRing();
        });
    });


    // ══════════════════════════════════════════════
    // 5. FORM VALIDATION
    // ══════════════════════════════════════════════
    function validateForm() {
        let valid = true;
        const allInputs = document.querySelectorAll('#prediction-form input[name]');

        allInputs.forEach(input => {
            const group   = input.closest('.field-group');
            const errSpan = group?.querySelector('.field-error span');

            if (input.value === '' || input.value === null) {
                if (errSpan) errSpan.textContent = 'This field is required';
                group?.classList.add('has-error');
                valid = false;
            } else if (input.type === 'number') {
                const val = parseFloat(input.value);
                const min = input.hasAttribute('min') ? parseFloat(input.min) : null;
                const max = input.hasAttribute('max') ? parseFloat(input.max) : null;

                if (min !== null && val < min) {
                    if (errSpan) errSpan.textContent = `Min value: ${min}`;
                    group?.classList.add('has-error');
                    valid = false;
                } else if (max !== null && val > max) {
                    if (errSpan) errSpan.textContent = `Max value: ${max}`;
                    group?.classList.add('has-error');
                    valid = false;
                }
            }
        });
        return valid;
    }


    // ══════════════════════════════════════════════
    // 6. FORM SUBMIT → POST /predict
    // ══════════════════════════════════════════════
    const form        = document.getElementById('prediction-form');
    const predictBtn  = document.getElementById('predict-btn');
    const btnContent  = document.getElementById('btn-content');
    const btnSpinner  = document.getElementById('btn-spinner');

    function setLoading(on) {
        if (on) {
            btnContent.classList.add('hidden');
            btnSpinner.classList.remove('hidden');
            predictBtn.disabled = true;
        } else {
            btnContent.classList.remove('hidden');
            btnSpinner.classList.add('hidden');
            predictBtn.disabled = false;
        }
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!validateForm()) {
            const firstErr = document.querySelector('.field-group.has-error');
            if (firstErr) {
                firstErr.classList.add('shake');
                setTimeout(() => firstErr.classList.remove('shake'), 350);
                firstErr.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
            return;
        }

        setLoading(true);

        // Collect all named inputs and convert to float
        const data = {};
        form.querySelectorAll('input[name]').forEach(inp => {
            if (inp.name) data[inp.name] = parseFloat(inp.value);
        });

        try {
            // ── Backend connection: POST /predict ──
            const res = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const result = await res.json();
            showResult(result);

        } catch (err) {
            console.error('Prediction error:', err);
            showResult({ _error: true });
        } finally {
            setLoading(false);
        }
    });


    // ══════════════════════════════════════════════
    // 7. RESULT MODAL
    // ══════════════════════════════════════════════
    const modal       = document.getElementById('result-modal');
    const modalTitle  = document.getElementById('modal-title');
    const modalMsg    = document.getElementById('modal-message');
    const riskBadge   = document.getElementById('modal-risk-badge');
    const riskText    = document.getElementById('modal-risk-text');
    const gaugeFill   = document.getElementById('gauge-fill');
    const gaugeIcon   = document.getElementById('gauge-icon');
    const closeBtn    = document.getElementById('modal-close-btn');
    const newBtn      = document.getElementById('modal-new-btn');

    const GAUGE_CIRC = 2 * Math.PI * 52; // ≈ 326.73

    function showResult(result) {
        // Reset state
        modal.classList.remove('status-success', 'status-warning', 'status-danger');
        riskBadge.classList.add('hidden');
        riskBadge.classList.remove('risk-low', 'risk-medium', 'risk-high');

        // ── Connection / server error ──
        if (result._error) {
            modal.classList.add('status-danger');
            gaugeIcon.innerHTML = '<i class="ph ph-wifi-slash"></i>';
            setGauge(0);
            modalTitle.textContent = 'Connection Error';
            modalMsg.textContent = 'Unable to reach the prediction server. Please ensure the Flask backend is running on port 5000.';
            openModal();
            return;
        }

        // ── Parse prediction from backend response ──
        // Backend returns: { "prediction": "Heart Disease Detected" } or { "prediction": "No Heart Disease" }
        let hasDisease = false;
        if (result.prediction !== undefined) {
            const p = String(result.prediction).toLowerCase();
            hasDisease = p.includes('detected') || p === '1' || (p.includes('disease') && !p.includes('no'));
        } else if (result.result !== undefined) {
            hasDisease = result.result == 1;
        }

        // ── Optional probability (from extended backend) ──
        let prob = null;
        if (result.probability !== undefined) {
            prob = Array.isArray(result.probability) ? result.probability[1] : Number(result.probability);
        }

        // ── Render UI based on prediction ──
        if (hasDisease) {
            const isHigh = prob === null || prob >= 0.7;
            if (isHigh) {
                modal.classList.add('status-danger');
                gaugeIcon.innerHTML = '<i class="ph ph-warning-octagon"></i>';
                modalTitle.textContent = 'High Risk Detected';
                riskBadge.classList.remove('hidden');
                riskBadge.classList.add('risk-high');
                riskText.textContent = 'HIGH RISK';
                setGauge(prob !== null ? prob : 0.85);
            } else {
                modal.classList.add('status-warning');
                gaugeIcon.innerHTML = '<i class="ph ph-warning"></i>';
                modalTitle.textContent = 'Elevated Risk';
                riskBadge.classList.remove('hidden');
                riskBadge.classList.add('risk-medium');
                riskText.textContent = 'MODERATE RISK';
                setGauge(prob);
            }
            modalMsg.innerHTML =
                'The model identified patterns consistent with cardiovascular disease. ' +
                '<strong style="color:#fff">Please consult a healthcare professional for a formal clinical diagnosis.</strong>';
        } else {
            modal.classList.add('status-success');
            gaugeIcon.innerHTML = '<i class="ph ph-heart"></i>';
            modalTitle.textContent = 'Minimal Risk';
            riskBadge.classList.remove('hidden');
            riskBadge.classList.add('risk-low');
            riskText.textContent = 'LOW RISK';
            setGauge(prob !== null ? 1 - prob : 0.88);
            modalMsg.textContent =
                'No significant indicators of heart disease found in the provided metrics. Continue maintaining a healthy lifestyle.';
        }

        openModal();
    }

    function setGauge(fraction) {
        const f = Math.min(Math.max(fraction, 0), 1);
        const offset = GAUGE_CIRC * (1 - f);
        gaugeFill.style.transition = 'none';
        gaugeFill.style.strokeDashoffset = GAUGE_CIRC;
        void gaugeFill.getBoundingClientRect(); // force reflow
        gaugeFill.style.transition = 'stroke-dashoffset 1.2s cubic-bezier(0.4,0,0.2,1), stroke 0.5s';
        gaugeFill.style.strokeDashoffset = offset;
    }

    function openModal() {
        modal.classList.remove('hidden');
        void modal.offsetHeight; // force reflow
        modal.classList.add('visible');
        document.body.style.overflow = 'hidden';
    }

    function closeModal() {
        modal.classList.remove('visible');
        document.body.style.overflow = '';
        setTimeout(() => modal.classList.add('hidden'), 350);
    }

    closeBtn.addEventListener('click', closeModal);

    newBtn.addEventListener('click', () => {
        closeModal();
        setTimeout(resetForm, 360);
    });

    // Close on backdrop click
    modal.addEventListener('click', (e) => {
        if (e.target === modal) closeModal();
    });

    // Close on Escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal.classList.contains('visible')) closeModal();
    });


    // ══════════════════════════════════════════════
    // 8. FORM RESET
    // ══════════════════════════════════════════════
    function resetForm() {
        form.reset();

        customSelects.forEach(sel => {
            const group       = sel.closest('.field-group');
            const valueText   = sel.querySelector('.select-value-text');
            const hiddenInput = sel.parentElement.querySelector('input[type="hidden"]');
            const opts        = sel.querySelectorAll('.select-options li');

            opts.forEach(o => o.classList.remove('selected', 'highlight'));
            valueText.textContent = 'Select…';
            hiddenInput.value = '';
            group.classList.remove('has-value', 'has-error', 'is-open');
        });

        form.querySelectorAll('input[type="number"]').forEach(inp => {
            inp.closest('.field-group')?.classList.remove('has-error');
        });

        updateCompletionRing();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }


    // ══════════════════════════════════════════════
    // 9. NAVBAR SCROLL SHADOW
    // ══════════════════════════════════════════════
    const nav = document.getElementById('top-nav');
    window.addEventListener('scroll', () => {
        nav.style.boxShadow = window.scrollY > 30
            ? '0 4px 40px rgba(0,0,0,0.4)'
            : 'none';
    }, { passive: true });


    // ══════════════════════════════════════════════
    // 10. INITIAL SETUP
    // ══════════════════════════════════════════════
    updateCompletionRing();

});