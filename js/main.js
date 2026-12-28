// Mobile menu toggle
const menuBtn = document.getElementById('menuBtn');
const mobileMenu = document.getElementById('mobileMenu');

function setMobileMenu(open) {
  mobileMenu.classList.toggle('hidden', !open);
  menuBtn.setAttribute('aria-expanded', String(open));
  const icon = menuBtn.querySelector('i');
  icon.classList.toggle('fa-bars', !open);
  icon.classList.toggle('fa-xmark', open);
}

menuBtn.addEventListener('click', () => {
  setMobileMenu(mobileMenu.classList.contains('hidden'));
});

document.querySelectorAll('#mobileMenu a').forEach(link => {
  link.addEventListener('click', () => setMobileMenu(false));
});

// Sticky header shadow on scroll
const header = document.getElementById('header');
window.addEventListener('scroll', () => {
  header.classList.toggle('scrolled', window.scrollY > 10);
});

// FAQ accordion
document.querySelectorAll('.faq-question').forEach(btn => {
  btn.addEventListener('click', () => {
    const item = btn.closest('.faq-item');
    const wasOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item').forEach(i => {
      i.classList.remove('open');
      i.querySelector('.faq-question').setAttribute('aria-expanded', 'false');
    });
    if (!wasOpen) {
      item.classList.add('open');
      btn.setAttribute('aria-expanded', 'true');
    }
  });
});

// Footer year
document.getElementById('year').textContent = new Date().getFullYear();

// Contact form -> WhatsApp
const contactForm = document.getElementById('contactForm');
contactForm.addEventListener('submit', (e) => {
  e.preventDefault();

  const name = document.getElementById('name').value.trim();
  const phone = document.getElementById('phone').value.trim();
  const service = document.getElementById('service').value;
  const message = document.getElementById('message').value.trim();

  if (!name || !phone) {
    alert('الرجاء تعبئة الاسم ورقم الجوال');
    return;
  }

  const text = [
    'طلب خدمة جديد من موقع فريق تكييف الرياض',
    `الاسم: ${name}`,
    `الجوال: ${phone}`,
    `الخدمة المطلوبة: ${service}`,
    `التفاصيل: ${message || 'لا يوجد'}`,
  ].join('\n');

  // Encode the entire message, not only the line breaks. A same-tab handoff
  // avoids popup blocking, and avoids deliberately clearing the form before the handoff.
  window.location.assign(`https://wa.me/966560409811?text=${encodeURIComponent(text)}`);
});
