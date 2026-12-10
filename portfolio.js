// Scroll behaviour for the portfolio: dims the ASCII portrait, fades the hero, reveals sections.
(() => {
  const root = document.documentElement;
  root.classList.add('js');

  const dim = document.querySelector('.dim');
  const hero = document.querySelector('.hero');
  const cue = document.querySelector('.scroll-cue');

  const onScroll = () => {
    const p = Math.min(1, Math.max(0, window.scrollY / (window.innerHeight * 0.75)));
    dim.style.opacity = (p * 0.9).toFixed(3);
    const heroOpacity = 1 - Math.min(1, p * 1.6);
    hero.style.opacity = heroOpacity.toFixed(3);
    hero.style.visibility = heroOpacity < 0.04 ? 'hidden' : 'visible';
    cue.classList.toggle('gone', p > 0.04);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  const items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    items.forEach((el) => io.observe(el));
  } else {
    items.forEach((el) => el.classList.add('in'));
  }
})();
