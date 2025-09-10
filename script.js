// --- BLOG Functionality with Local Storage ---
const blogForm = document.getElementById('blogForm');
const blogPostsDiv = document.getElementById('blogPosts');

function renderBlogPosts() {
    blogPostsDiv.innerHTML = '';
    const posts = JSON.parse(localStorage.getItem('blogPosts') || '[]');
    posts.reverse().forEach(post => {
        const div = document.createElement('div');
        div.className = 'blog-post';
        div.innerHTML = `<h3>${post.title}</h3><p>${post.content}</p>`;
        blogPostsDiv.appendChild(div);
    });
}

blogForm.addEventListener('submit', function(e) {
    e.preventDefault();
    const title = document.getElementById('blogTitle').value;
    const content = document.getElementById('blogContent').value;
    let posts = JSON.parse(localStorage.getItem('blogPosts') || '[]');
    posts.push({ title, content });
    localStorage.setItem('blogPosts', JSON.stringify(posts));
    blogForm.reset();
    renderBlogPosts();
});

renderBlogPosts();

// --- Contact Form (Email Preview) ---
const contactForm = document.getElementById('contactForm');
const emailPreview = document.getElementById('emailPreview');
contactForm.addEventListener('submit', function(e) {
    e.preventDefault();
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const subject = document.getElementById('subject').value;
    const message = document.getElementById('message').value;
        const mailto = `mailto:${encodeURIComponent('rajalakshmi.kanasani@version1.com')}?cc=${encodeURIComponent(email)}&subject=${encodeURIComponent(subject)}&body=${encodeURIComponent('Hi Rajalakshmi,\n\n' + message + '\n\nRegards, ' + name)}`;
    window.location.href = mailto;
   
    emailPreview.innerHTML = `
        <h3>Structured Email:</h3>
        <b>From:</b> ${name} (${email} ${subject})<br>
        <b>Message:</b><br>${message}
    `;
    contactForm.reset();
});


// --- Dark Mode Toggle with LocalStorage ---
const darkToggle = document.getElementById('themeToggle');
function setDarkMode(on) {
    document.body.classList.toggle('dark-mode', on);
    localStorage.setItem('darkMode', on);
    darkToggle.textContent = on ? 'Light mode' : 'Dark mode';
}
darkToggle.addEventListener('click', function() {
    setDarkMode(!document.body.classList.contains('dark-mode'));
});
if(localStorage.getItem('darkMode') === 'true') setDarkMode(true);

// --- Accessibility: Font Size and Font Color ---
const fontSizeSelect = document.getElementById('fontSizeSelect');
const fontColorPicker = document.getElementById('fontColorPicker');

fontSizeSelect.addEventListener('change', function() {
    document.body.style.fontSize = fontSizeSelect.value;
    localStorage.setItem('fontSize', fontSizeSelect.value);
});
fontColorPicker.addEventListener('input', function() {
    document.body.style.color = fontColorPicker.value;
    localStorage.setItem('fontColor', fontColorPicker.value);
});

// Restore settings
if(localStorage.getItem('fontSize')) {
    document.body.style.fontSize = localStorage.getItem('fontSize');
    fontSizeSelect.value = localStorage.getItem('fontSize');
}
if(localStorage.getItem('fontColor')) {
    document.body.style.color = localStorage.getItem('fontColor');
    fontColorPicker.value = localStorage.getItem('fontColor');
}
