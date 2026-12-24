// Opens and closes the welcome window. Closing already works without this file
// (a plain HTML form); this adds clicking outside, and remembers in the address
// that the visitor is at the pond, so Back from a gallery doesn't reopen it.
const welcome = document.querySelector<HTMLDialogElement & { fit(): void }>('#welcome')!;

const setHash = (hash: string) =>
  history.replaceState(history.state, '', location.pathname + location.search + hash);

welcome.addEventListener('close', () => setHash('#pond'));

welcome.addEventListener('click', (event) => {
  if ((event.target as Element).closest('.paper, .portrait, .text')) return;
  welcome.close();
  setHash('#pond');
  // The pond is in plain view behind the window, so clicking a flower there
  // opens it in one go instead of only closing the window.
  document
    .elementsFromPoint(event.clientX, event.clientY)
    .find((el) => el.closest('.pond a'))
    ?.closest<HTMLAnchorElement>('.pond a')
    ?.click();
});

for (const button of document.querySelectorAll<HTMLButtonElement>('[commandfor="welcome"]')) {
  button.removeAttribute('commandfor'); // older browsers don't know it, so handle it here for everyone
  button.addEventListener('click', () => {
    welcome.showModal();
    welcome.fit();
    setHash('');
  });
}

// The shrinking motion is for closing and reopening, not for the first visit.
requestAnimationFrame(() => requestAnimationFrame(() => welcome.classList.add('ready')));
