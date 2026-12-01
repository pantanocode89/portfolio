// Home page: scroll reveal and mobile contact button.
(() => {
  const items = document.querySelectorAll('.x-rv');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting || e.boundingClientRect.top < 0) { e.target.classList.add('is-in'); io.unobserve(e.target); }
    }), { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    items.forEach((el) => io.observe(el));
  } else items.forEach((el) => el.classList.add('is-in'));

  const sticky = document.querySelector('.x-sticky');
  const contact = document.querySelector('#contact');
  if (sticky && contact) {
    let contactVisible = false;
    const update = () => sticky.classList.toggle('is-hidden', contactVisible || window.scrollY < window.innerHeight * 0.6);
    new IntersectionObserver((e) => { contactVisible = e[0].isIntersecting; update(); }, { threshold: 0.1 }).observe(contact);
    window.addEventListener('scroll', update, { passive: true });
    update();
  }
})();
