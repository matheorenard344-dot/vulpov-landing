// Mesure d'audience : envoie un événement à Vercel Web Analytics s'il est chargé, sinon ne fait rien.
function track(name, props) {
    try {
        if (typeof window.va === 'function') window.va('event', { name, data: props });
    } catch (e) { /* la mesure ne doit jamais casser la page */ }
}

document.addEventListener('DOMContentLoaded', () => {
    // Navbar Scroll Effect
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        navbar.classList.toggle('scrolled', window.scrollY > 50);
    }, { passive: true });

    // Intersection Observer for Reveal Animations
    const revealElements = document.querySelectorAll('.reveal');
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    revealElements.forEach(element => {
        revealObserver.observe(element);
    });

    // Mobile Menu Toggle
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const navLinks = document.querySelector('.nav-links');

    function setMenu(open) {
        if (!mobileMenuToggle) return;
        navLinks.classList.toggle('open', open);
        mobileMenuToggle.setAttribute('aria-expanded', String(open));
        mobileMenuToggle.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
    }

    if (mobileMenuToggle) {
        mobileMenuToggle.addEventListener('click', () => {
            setMenu(!navLinks.classList.contains('open'));
        });
        // Un clic sur un lien ou un bouton du menu le referme
        navLinks.addEventListener('click', (e) => {
            if (e.target.closest('a, button')) setMenu(false);
        });
    }

    // Modal Logic (accessible : Échap, focus piégé dans la fenêtre, retour du focus à la fermeture)
    const modal = document.getElementById('contact-modal');
    const openBtns = document.querySelectorAll('.open-modal-btn');
    const closeBtn = modal ? modal.querySelector('.close-modal') : null;
    let lastFocused = null;

    function focusables() {
        return [...modal.querySelectorAll('button, input, a[href], [tabindex]:not([tabindex="-1"])')]
            .filter(el => !el.disabled && el.offsetParent !== null);
    }

    function openModal(btn) {
        lastFocused = btn || document.activeElement;
        modal.classList.add('show');
        modal.setAttribute('aria-hidden', 'false');
        document.body.style.overflow = 'hidden'; // prevent scrolling
        const first = modal.querySelector('input');
        if (first) setTimeout(() => first.focus(), 50);
    }

    function closeModal() {
        modal.classList.remove('show');
        modal.setAttribute('aria-hidden', 'true');
        document.body.style.overflow = '';
        if (lastFocused && typeof lastFocused.focus === 'function') lastFocused.focus();
    }

    if (modal) {
        openBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                openModal(btn);
                track('demo_modal_open', { cta: btn.textContent.trim() });
            });
        });

        closeBtn.addEventListener('click', closeModal);

        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });

        document.addEventListener('keydown', (e) => {
            if (!modal.classList.contains('show')) return;
            if (e.key === 'Escape') { closeModal(); return; }
            if (e.key === 'Tab') {
                const els = focusables();
                if (!els.length) return;
                const first = els[0], last = els[els.length - 1];
                if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
                else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
            }
        });
    }

    // Échap referme aussi le menu mobile
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && navLinks && navLinks.classList.contains('open')) {
            setMenu(false);
            mobileMenuToggle.focus();
        }
    });

    // Form Submission Logic
    const leadForm = document.getElementById('lead-form');
    if (leadForm) {
        leadForm.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const submitBtn = document.getElementById('submit-btn');
            const successMsg = document.getElementById('form-success');
            const errorMsg = document.getElementById('form-error');
            
            submitBtn.textContent = 'Envoi en cours...';
            submitBtn.disabled = true;

            const formData = new FormData(leadForm);
            // Append _captcha to hide formsubmit captcha if used
            formData.append('_captcha', 'false');

            // Envoi via l'API FormSubmit.co
            fetch('https://formsubmit.co/ajax/contact@vulpov.fr', {
                method: 'POST',
                body: formData,
                headers: {
                    'Accept': 'application/json'
                }
            })
            .then(response => response.json().catch(() => ({})).then(data => {
                // FormSubmit renvoie { success: "true" } quand l'envoi a vraiment fonctionné
                const ok = response.ok && String(data.success) === 'true';
                if (!ok) throw new Error(data.message || `HTTP ${response.status}`);
            }))
            .then(() => {
                successMsg.style.display = 'block';
                errorMsg.style.display = 'none';
                leadForm.reset();
                track('lead_submitted');
            })
            .catch(error => {
                // Échec réel : on ne prétend pas que la demande est partie
                console.error('Envoi du formulaire impossible :', error);
                successMsg.style.display = 'none';
                errorMsg.style.display = 'block';
                track('lead_error');
            })
            .finally(() => {
                submitBtn.textContent = 'Envoyer la demande';
                submitBtn.disabled = false;
            });
        });
    }

    // Smooth Scroll for Anchors
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                const headerOffset = 80;
                const elementPosition = targetElement.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

                const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
                window.scrollTo({
                    top: offsetPosition,
                    behavior: reduceMotion ? 'auto' : 'smooth'
                });

                // Le focus clavier suit la section atteinte
                if (!targetElement.hasAttribute('tabindex')) targetElement.setAttribute('tabindex', '-1');
                targetElement.focus({ preventScroll: true });
            }
        });
    });

    // FAQ Accordion Logic (aria-expanded + hauteur réelle de la réponse, sans réponse coupée)
    const accordions = document.querySelectorAll('.faq-accordion');
    function setFaq(acc, open) {
        const btn = acc.querySelector('.faq-question');
        const answer = acc.querySelector('.faq-answer');
        acc.classList.toggle('active', open);
        btn.setAttribute('aria-expanded', String(open));
        answer.style.maxHeight = open ? answer.scrollHeight + 'px' : '0px';
    }
    accordions.forEach((acc, i) => {
        const btn = acc.querySelector('.faq-question');
        const answer = acc.querySelector('.faq-answer');
        answer.id = answer.id || `faq-answer-${i + 1}`;
        btn.setAttribute('aria-controls', answer.id);
        btn.setAttribute('aria-expanded', 'false');
        const icon = btn.querySelector('.faq-icon');
        if (icon) icon.setAttribute('aria-hidden', 'true');
        btn.addEventListener('click', () => {
            const isActive = acc.classList.contains('active');
            accordions.forEach(other => setFaq(other, false));
            if (!isActive) setFaq(acc, true);
        });
    });

    // Inclinaison 3D des appareils (téléphone et tablette) qui suit la souris, avec reflet lumineux.
    // Uniquement sur ordinateur (souris) et si l'utilisateur n'a pas demandé à réduire les animations.
    const canTilt = window.matchMedia('(hover: hover) and (pointer: fine)').matches
        && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (canTilt) {
        document.querySelectorAll('.device-mockup').forEach(device => {
            let frame = null;
            device.addEventListener('mousemove', e => {
                const rect = device.getBoundingClientRect();
                const x = (e.clientX - rect.left) / rect.width - 0.5;  // -0.5 à 0.5
                const y = (e.clientY - rect.top) / rect.height - 0.5;
                if (frame) cancelAnimationFrame(frame);
                frame = requestAnimationFrame(() => {
                    device.classList.add('is-tilting');
                    device.style.setProperty('--ry', `${(x * 16).toFixed(2)}deg`);
                    device.style.setProperty('--rx', `${(-y * 12).toFixed(2)}deg`);
                    device.style.setProperty('--gx', `${((x + 0.5) * 100).toFixed(1)}%`);
                    device.style.setProperty('--gy', `${((y + 0.5) * 100).toFixed(1)}%`);
                });
            });
            device.addEventListener('mouseleave', () => {
                if (frame) cancelAnimationFrame(frame);
                device.classList.remove('is-tilting');
                device.style.setProperty('--ry', '0deg');
                device.style.setProperty('--rx', '0deg');
            });
        });
    }

    // Vidéos en boucle : lecture seulement à l'écran, jamais si l'utilisateur a mis en pause ou réduit les animations
    if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        document.querySelectorAll('.loop-video').forEach(video => {
            let visible = false, stopped = false;
            video.addEventListener('pause', () => { if (visible && !document.hidden) stopped = true; });
            video.addEventListener('play', () => { stopped = false; });
            new IntersectionObserver(([entry]) => {
                visible = entry.isIntersecting;
                if (!visible) video.pause();
                else if (!stopped) video.play().catch(() => {});
            }, { threshold: 0.35 }).observe(video);
        });
    }

    // Mouse tracking glow effect
    document.querySelectorAll('.feature-card, .pricing-card, .roi-card').forEach(card => {
        card.classList.add('glow-card');
        card.addEventListener('mousemove', e => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            card.style.setProperty('--mouse-x', `${x}px`);
            card.style.setProperty('--mouse-y', `${y}px`);
        });
    });
});
