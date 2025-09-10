const apiBase = '';

async function api(path, options = {}) {
  const res = await fetch(apiBase + path, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  if (!res.ok) {
    let error = 'Request failed';
    try {
      const data = await res.json();
      error = data.error || error;
    } catch {}
    throw new Error(error);
  }
  try { return await res.json(); } catch { return {}; }
}

const loginForm = document.getElementById('loginForm');
const logoutBtn = document.getElementById('logoutBtn');
const authStatus = document.getElementById('authStatus');
const blogForm = document.getElementById('blogForm');
const blogTitle = document.getElementById('blogTitle');
const blogContent = document.getElementById('blogContent');
const blogPostsDiv = document.getElementById('blogPosts');

let currentUser = null;

function setAuthUI() {
  if (currentUser) {
    authStatus.textContent = `Logged in as ${currentUser.username} (${currentUser.role})`;
    loginForm.style.display = 'none';
    logoutBtn.style.display = 'inline-block';
    blogForm.style.display = 'block';
  } else {
    authStatus.textContent = 'Not logged in';
    loginForm.style.display = 'flex';
    logoutBtn.style.display = 'none';
    blogForm.style.display = 'none';
  }
}

async function loadMe() {
  const { user } = await api('/api/auth/me');
  currentUser = user;
  setAuthUI();
}

loginForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const { user } = await api('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        username: document.getElementById('username').value,
        password: document.getElementById('password').value
      })
    });
    currentUser = user;
    setAuthUI();
    await renderPosts();
  } catch (err) {
    alert(err.message);
  }
});

logoutBtn.addEventListener('click', async () => {
  await api('/api/auth/logout', { method: 'POST' });
  currentUser = null;
  setAuthUI();
  await renderPosts();
});

blogForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/posts', {
      method: 'POST',
      body: JSON.stringify({ title: blogTitle.value, content: blogContent.value })
    });
    blogForm.reset();
    await renderPosts();
  } catch (err) {
    alert(err.message);
  }
});

async function renderPosts() {
  const { posts } = await api('/api/posts');
  blogPostsDiv.innerHTML = '';
  posts.forEach(post => {
    const div = document.createElement('div');
    div.className = 'blog-post';
    const canEdit = currentUser && (currentUser.role === 'admin' || currentUser.id === post.author_id);
    div.innerHTML = `
      <h3>${post.title}</h3>
      <div style="font-size:12px;color:#666;">by ${post.author} • ${new Date(post.created_at).toLocaleString()}</div>
      <p>${post.content}</p>
      ${canEdit ? `
        <button data-action="edit">Edit</button>
        <button data-action="delete">Delete</button>
      ` : ''}
    `;
    if (canEdit) {
      div.querySelector('[data-action="edit"]').addEventListener('click', async () => {
        const newTitle = prompt('New title', post.title);
        if (newTitle === null) return;
        const newContent = prompt('New content', post.content);
        if (newContent === null) return;
        try {
          await api(`/api/posts/${post.id}`, {
            method: 'PUT',
            body: JSON.stringify({ title: newTitle, content: newContent })
          });
          await renderPosts();
        } catch (err) { alert(err.message); }
      });
      div.querySelector('[data-action="delete"]').addEventListener('click', async () => {
        if (!confirm('Delete this post?')) return;
        try {
          await api(`/api/posts/${post.id}`, { method: 'DELETE' });
          await renderPosts();
        } catch (err) { alert(err.message); }
      });
    }
    blogPostsDiv.appendChild(div);
  });
}

(async function init() {
  try {
    await loadMe();
  } catch {}
  await renderPosts();
})();


