const API_BASE = 'http://localhost:8011';

// Глобальное состояние
let selectedUserId = null;
let selectedUserName = null;

// Элементы DOM
const usersListEl = document.getElementById('users-list');
const selectedUserInfoEl = document.getElementById('selected-user-info');
const createPostForm = document.getElementById('create-post-form');
const postUserIdInput = document.getElementById('post-user-id');
const postsListEl = document.getElementById('posts-list');
const postDetailEl = document.getElementById('post-detail');

// Загрузка всех пользователей
async function loadUsers() {
    try {
        const res = await fetch(`${API_BASE}/users`);
        if (!res.ok) throw new Error('Ошибка загрузки пользователей');
        const users = await res.json();
        renderUsers(users);
    } catch (err) {
        console.error(err);
        alert('Не удалось загрузить пользователей');
    }
}

// Отображение списка пользователей
function renderUsers(users) {
    usersListEl.innerHTML = '';
    users.forEach(user => {
        const userDiv = document.createElement('div');
        userDiv.className = 'user-item';

        const infoSpan = document.createElement('span');
        infoSpan.className = 'user-info';
        infoSpan.textContent = `${user.name} (${user.email}) — ${user.phone}`;
        infoSpan.onclick = () => selectUser(user.id, user.name);

        const actionsDiv = document.createElement('div');
        actionsDiv.className = 'user-actions';

        const viewPostsBtn = document.createElement('button');
        viewPostsBtn.textContent = '📋 Посты';
        viewPostsBtn.onclick = () => selectUser(user.id, user.name);

        const deleteBtn = document.createElement('button');
        deleteBtn.textContent = '❌ Удалить';
        deleteBtn.onclick = (e) => {
            e.stopPropagation();
            deleteUser(user.id);
        };

        actionsDiv.appendChild(viewPostsBtn);
        actionsDiv.appendChild(deleteBtn);

        userDiv.appendChild(infoSpan);
        userDiv.appendChild(actionsDiv);
        usersListEl.appendChild(userDiv);
    });
}

// Выбор пользователя
function selectUser(userId, userName) {
    selectedUserId = userId;
    selectedUserName = userName;
    selectedUserInfoEl.textContent = `Выбран: ${userName} (ID: ${userId})`;
    postUserIdInput.value = userId;
    createPostForm.style.display = 'flex';
    loadPosts(userId);
}

// Удаление пользователя
async function deleteUser(userId) {
    if (!confirm('Удалить пользователя? Все его посты также будут удалены.')) return;
    try {
        const res = await fetch(`${API_BASE}/users/${userId}`, { method: 'DELETE' });
        if (!res.ok && res.status !== 204) throw new Error('Ошибка удаления');
        if (selectedUserId === userId) {
            selectedUserId = null;
            selectedUserName = null;
            selectedUserInfoEl.textContent = 'Пользователь не выбран';
            createPostForm.style.display = 'none';
            postsListEl.innerHTML = '';
        }
        loadUsers();
    } catch (err) {
        console.error(err);
        alert('Не удалось удалить пользователя');
    }
}

// Создание пользователя
document.getElementById('create-user-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('user-name').value.trim();
    const email = document.getElementById('user-email').value.trim();
    const phone = document.getElementById('user-phone').value.trim();

    if (!name || !email || !phone) return alert('Заполните все поля');

    try {
        const res = await fetch(`${API_BASE}/user/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, phone })
        });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Ошибка создания');
        }
        const newUser = await res.json();
        alert(`Пользователь ${newUser.name} создан!`);
        document.getElementById('create-user-form').reset();
        loadUsers();
    } catch (err) {
        console.error(err);
        alert(err.message);
    }
});

// Загрузка постов выбранного пользователя
async function loadPosts(userId) {
    try {
        const res = await fetch(`${API_BASE}/users/${userId}/posts`);
        if (!res.ok) throw new Error('Ошибка загрузки постов');
        const posts = await res.json();
        renderPosts(posts);
    } catch (err) {
        console.error(err);
        postsListEl.innerHTML = '<p>Не удалось загрузить посты</p>';
    }
}

// Отображение списка постов
function renderPosts(posts) {
    postsListEl.innerHTML = '';
    if (posts.length === 0) {
        postsListEl.innerHTML = '<p>У пользователя пока нет постов</p>';
        return;
    }

    posts.forEach(post => {
        const postDiv = document.createElement('div');
        postDiv.className = 'post-item';

        const infoSpan = document.createElement('span');
        infoSpan.className = 'post-info';
        infoSpan.textContent = `${post.title} (${new Date(post.create_at).toLocaleString()})`;
        infoSpan.onclick = () => viewPostById(post.id);

        const actionsDiv = document.createElement('div');
        actionsDiv.className = 'post-actions';

        const viewBtn = document.createElement('button');
        viewBtn.textContent = '👁️ Просмотр';
        viewBtn.onclick = () => viewPostById(post.id);

        actionsDiv.appendChild(viewBtn);
        postDiv.appendChild(infoSpan);
        postDiv.appendChild(actionsDiv);
        postsListEl.appendChild(postDiv);
    });
}

// Создание поста
createPostForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!selectedUserId) return alert('Сначала выберите пользователя');

    const title = document.getElementById('post-title').value.trim();
    const content = document.getElementById('post-content').value.trim();

    if (!title || !content) return alert('Заполните заголовок и содержание');

    try {
        const res = await fetch(`${API_BASE}/post/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, content, user_id: selectedUserId })
        });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Ошибка создания поста');
        }
        const newPost = await res.json();
        alert(`Пост "${newPost.title}" создан!`);
        document.getElementById('post-title').value = '';
        document.getElementById('post-content').value = '';
        loadPosts(selectedUserId);
    } catch (err) {
        console.error(err);
        alert(err.message);
    }
});

// Просмотр поста по ID (из формы)
document.getElementById('view-post-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const postId = document.getElementById('post-id-input').value.trim();
    if (!postId) return;
    await viewPostById(postId);
});

// Функция просмотра поста
async function viewPostById(postId) {
    try {
        const res = await fetch(`${API_BASE}/posts/${postId}`);
        if (!res.ok) {
            if (res.status === 404) throw new Error('Пост не найден');
            throw new Error('Ошибка загрузки поста');
        }
        const post = await res.json();
        renderPostDetail(post);
    } catch (err) {
        console.error(err);
        alert(err.message);
        postDetailEl.innerHTML = '';
    }
}

// Отображение деталей поста
function renderPostDetail(post) {
    postDetailEl.innerHTML = `
        <h3>${post.title}</h3>
        <p><strong>Автор:</strong> ${post.author.name} (${post.author.phone})</p>
        <p><strong>Дата:</strong> ${new Date(post.create_at).toLocaleString()}</p>
        <p><strong>Содержание:</strong> ${post.content}</p>
    `;
}

// Инициализация
loadUsers();