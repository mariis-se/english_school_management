let token = sessionStorage.getItem("access_token") || "";
let currentUser = null;
let currentPage = "dashboard";
let currentRows = [];
let editingId = null;
let editingEntity = null;

const levels = ["A1", "A2", "B1", "B2", "C1", "C2"];

const translations = {
    ADMIN: "Администратор",
    STUDENT: "Ученик",
    ACTIVE: "Активен",
    EXPIRED: "Просрочен",
    COMPLETED: "Завершён",
    CANCELLED: "Отменён",
    SCHEDULED: "Запланировано",
    GROUP: "Групповое",
    INDIVIDUAL: "Индивидуальное"
};


// Настройки сущностей и их полей

const entities = {

    students: {
        title: "Ученики",

        columns: {
            id: "ID",
            first_name: "Имя",
            last_name: "Фамилия",
            email: "Email",
            phone: "Телефон",
            english_level: "Уровень",
            group_id: "Группа"
        },

        fields: [
            ["first_name", "Имя", "text"],
            ["last_name", "Фамилия", "text"],
            ["email", "Email", "email"],
            ["phone", "Телефон", "text", "optional"],
            ["english_level", "Уровень", "select", levels],
            ["group_id", "Учебная группа", "relation", "groups"]
        ]
    },

    teachers: {
        title: "Преподаватели",

        columns: {
            id: "ID",
            first_name: "Имя",
            last_name: "Фамилия",
            email: "Email",
            qualification: "Квалификация",
            experience_years: "Опыт, лет"
        },

        fields: [
            ["first_name", "Имя", "text"],
            ["last_name", "Фамилия", "text"],
            ["email", "Email", "email"],
            ["phone", "Телефон", "text", "optional"],
            ["qualification", "Квалификация", "text"],
            ["experience_years", "Опыт работы, лет", "number"]
        ]
    },

    groups: {
        title: "Учебные группы",

        columns: {
            id: "ID",
            name: "Название",
            english_level: "Уровень",
            lesson_type: "Тип",
            max_students: "Вместимость",
            classroom: "Аудитория",
            teacher_id: "Преподаватель"
        },

        fields: [
            ["name", "Название", "text"],
            ["english_level", "Уровень", "select", levels],
            ["lesson_type", "Тип занятий", "select",
                ["GROUP", "INDIVIDUAL"]],
            ["max_students", "Максимум учеников", "number"],
            ["classroom", "Аудитория", "text"],
            ["teacher_id", "Преподаватель", "relation", "teachers"]
        ]
    },

    subscriptions: {
        title: "Абонементы",

        columns: {
            id: "ID",
            name: "Название",
            student_id: "Ученик",
            price: "Стоимость",
            total_lessons: "Всего",
            remaining_lessons: "Осталось",
            start_date: "Начало",
            end_date: "Окончание",
            status: "Статус"
        },

        fields: [
            ["name", "Название", "text"],
            ["student_id", "Ученик", "relation", "students"],
            ["price", "Стоимость", "decimal"],
            ["total_lessons", "Количество занятий", "number"],
            ["start_date", "Дата начала", "date"],
            ["end_date", "Дата окончания", "date"]
        ]
    },

    lessons: {
        title: "Расписание",

        columns: {
            id: "ID",
            topic: "Тема занятия",
            group_id: "Группа",
            start_time: "Дата и время",
            duration_minutes: "Длительность, мин",
            status: "Статус"
        },

        fields: [
            ["topic", "Тема занятия", "text"],
            ["group_id", "Группа", "relation", "groups"],
            ["start_time", "Дата и время", "datetime-local"],
            ["duration_minutes", "Длительность, мин", "number"]
        ]
    }
};


const relations = {};


// Вспомогательные функции

function $(id) {
    return document.getElementById(id);
}


// Безопасный вывод текста в HTML

function escapeHtml(value) {

    return String(value ?? "—")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}


// Отправка HTTP-запросов

async function api(url, method = "GET", data = null) {

    const headers = {};

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const options = {
        method: method,
        headers: headers
    };

    if (data instanceof URLSearchParams) {

        headers["Content-Type"] =
            "application/x-www-form-urlencoded";

        options.body = data;

    } else if (data !== null) {

        headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(data);
    }

    const response = await fetch(url, options);

    if (response.status === 204) {
        return null;
    }

    const result = await response.json();

    if (!response.ok) {

        if (
            response.status === 401 &&
            url !== "/api/auth/login" &&
            token
        ) {
            clearSession();
        }

        let message = result.detail || "Ошибка запроса";

        if (Array.isArray(message)) {
            message = message.map(item => item.msg).join("; ");
        }

        throw new Error(message);
    }

    return result;
}


// Уведомления

function notify(message, error = false) {

    const element = $("notification");

    element.textContent = message;

    element.className = error
        ? "notification error"
        : "notification";
}


function clearNotification() {
    $("notification").classList.add("hidden");
}


// Переключение между входом и регистрацией

function showAuth(mode) {

    $("login-form").classList.toggle(
        "hidden", mode !== "login"
    );

    $("register-form").classList.toggle(
        "hidden", mode !== "register"
    );

    $("login-tab").classList.toggle(
        "active", mode === "login"
    );

    $("register-tab").classList.toggle(
        "active", mode === "register"
    );

    $("auth-message").textContent = "";
}


// Вход в систему

$("login-form").addEventListener("submit", async event => {

    event.preventDefault();

    const form = new FormData(event.target);

    $("auth-message").textContent = "";

    try {

        const data = new URLSearchParams({
            username: form.get("email"),
            password: form.get("password"),
            grant_type: "password"
        });

        const result = await api(
            "/api/auth/login",
            "POST",
            data
        );

        token = result.access_token;

        sessionStorage.setItem("access_token", token);

        event.target.reset();

        await startApplication();

    } catch (error) {

        $("auth-message").textContent = error.message;
    }
});


// Регистрация

$("register-form").addEventListener("submit", async event => {

    event.preventDefault();

    const data = Object.fromEntries(
        new FormData(event.target)
    );

    try {

        await api("/api/auth/register", "POST", data);

        event.target.reset();

        showAuth("login");

        $("auth-message").textContent =
            "Регистрация успешна. Теперь войдите в систему.";

        $("login-form").elements.email.value = data.email;

    } catch (error) {

        $("auth-message").textContent = error.message;
    }
});


// Очистка сессии

function clearSession() {

    token = "";
    currentUser = null;

    sessionStorage.removeItem("access_token");

    $("application").classList.add("hidden");
    $("auth-screen").classList.remove("hidden");

    $("content").replaceChildren();

    closeEditor();
    showAuth("login");
}


// Выход из системы

async function logout() {

    try {

        await api("/api/auth/logout", "POST");

    } catch (error) {

        clearSession();

        $("auth-message").textContent =
            "Локальный сеанс завершён. Сервер: " +
            error.message;

        return;
    }

    clearSession();
}


// Запуск приложения после авторизации

async function startApplication() {

    currentUser = await api("/api/auth/me");

    $("auth-screen").classList.add("hidden");
    $("application").classList.remove("hidden");

    $("user-name").textContent =
        currentUser.first_name + " " + currentUser.last_name;

    $("user-role").textContent =
        translations[currentUser.role] || currentUser.role;

    $("avatar").textContent =
        currentUser.first_name.charAt(0).toUpperCase();

    buildNavigation();

    if (currentUser.role === "ADMIN") {
        await openPage("dashboard");
    } else {
        await openPage("profile");
    }
}


// Формирование бокового меню

function buildNavigation() {

    const menu = currentUser.role === "ADMIN"
        ? [
            ["dashboard", "Главная"],
            ["students", "Ученики"],
            ["teachers", "Преподаватели"],
            ["groups", "Учебные группы"],
            ["subscriptions", "Абонементы"],
            ["lessons", "Расписание"]
        ]
        : [
            ["profile", "Мой профиль"],
            ["my-group", "Моя группа"],
            ["my-subscriptions", "Мои абонементы"],
            ["my-lessons", "Моё расписание"]
        ];

    $("navigation").innerHTML = menu.map(([id, title]) => `
        <button class="nav-button"
                data-page="${id}"
                onclick="openPage('${id}')">
            ${title}
        </button>
    `).join("");
}


// Открытие страницы

async function openPage(page) {

    currentPage = page;

    clearNotification();

    document.querySelectorAll(".nav-button").forEach(button => {

        button.classList.toggle(
            "active",
            button.dataset.page === page
        );
    });

    $("content").innerHTML =
        '<div class="panel">Загрузка данных...</div>';

    try {

        if (page === "dashboard") {

            await showDashboard();

        } else if (entities[page] && currentUser.role === "ADMIN") {

            await showEntity(page);

        } else {

            await showStudentPage(page);
        }

    } catch (error) {

        $("content").innerHTML = "";

        notify(error.message, true);
    }
}


// Главная страница администратора

async function showDashboard() {

    $("page-title").textContent = "Главная";

    const names = Object.keys(entities);

    const data = await Promise.all(
        names.map(name => api(`/api/${name}`))
    );

    const cards = names.map((name, index) => `
        <button class="stat-card"
                onclick="openPage('${name}')">

            <span>${entities[name].title}</span>
            <strong>${data[index].length}</strong>

        </button>
    `).join("");

    $("content").innerHTML = `

        <div class="welcome">

            <h2>
                Добро пожаловать,
                ${escapeHtml(currentUser.first_name)}!
            </h2>

            <p>
                Управляйте учебными группами, преподавателями,
                учениками и расписанием в единой системе.
            </p>

        </div>

        <div class="stats">${cards}</div>

        <div class="panel">

            <h3>О системе</h3>

            <p>English School Management System</p>

            <p class="muted">
                Python · FastAPI · PostgreSQL · SQLAlchemy
            </p>

            <p>
                Данные получаются из PostgreSQL через REST API.
            </p>

            <a href="/docs" target="_blank">
                Открыть Swagger
            </a>

        </div>
    `;
}


// Загрузка связанных сущностей

async function loadRelations() {

    const names = ["students", "teachers", "groups"];

    const results = await Promise.all(
        names.map(name => api(`/api/${name}`))
    );

    names.forEach((name, index) => {
        relations[name] = results[index];
    });
}


// Преобразование данных для отображения

function displayValue(key, value) {

    if (value === null || value === undefined) {
        return "—";
    }

    const relationNames = {
        group_id: "groups",
        teacher_id: "teachers",
        student_id: "students"
    };

    if (relationNames[key]) {

        const item = (relations[relationNames[key]] || [])
            .find(row => row.id === value);

        if (item) {

            return escapeHtml(
                item.name ||
                `${item.first_name} ${item.last_name}`
            );
        }
    }

    if (key === "status") {

        const color = {
            ACTIVE: "green",
            EXPIRED: "red",
            COMPLETED: "gray",
            CANCELLED: "red",
            SCHEDULED: ""
        }[value] || "";

        return `<span class="badge ${color}">
            ${escapeHtml(translations[value] || value)}
        </span>`;
    }

    if (key === "english_level") {

        return `<span class="badge">
            ${escapeHtml(value)}
        </span>`;
    }

    if (key === "price") {

        return escapeHtml(
            Number(value).toLocaleString("ru-RU") + " ₽"
        );
    }

    if (key === "start_time") {

        return escapeHtml(
            new Date(value).toLocaleString("ru-RU")
        );
    }

    if (key === "start_date" || key === "end_date") {

        return escapeHtml(
            String(value).split("-").reverse().join(".")
        );
    }

    return escapeHtml(translations[value] || value);
}


// Формирование таблицы

function createTable(entity, rows, editable = true) {

    if (!rows.length) {
        return '<div class="empty">Нет записей</div>';
    }

    const columns = Object.entries(entities[entity].columns);

    const headers = columns.map(
        ([key, label]) => `<th>${label}</th>`
    ).join("");

    const body = rows.map(row => {

        const cells = columns.map(([key]) => `
            <td>${displayValue(key, row[key])}</td>
        `).join("");

        const id = Number(row.id);

        const useLesson =
            entity === "subscriptions" &&
            row.status === "ACTIVE"
                ? `<button class="success"
                           onclick="useLesson(${id})">
                       Списать занятие
                   </button>`
                : "";

        const actions = editable ? `

            <td>
                <div class="actions">

                    ${useLesson}

                    <button class="secondary"
                        onclick="openEditor('${entity}', ${id})">
                        Изменить
                    </button>

                    <button class="danger"
                        onclick="deleteRecord('${entity}', ${id})">
                        Удалить
                    </button>

                </div>
            </td>

        ` : "";

        return `<tr>${cells}${actions}</tr>`;

    }).join("");

    return `
        <div class="table-wrapper">

            <table>

                <thead>
                    <tr>
                        ${headers}
                        ${editable ? "<th>Действия</th>" : ""}
                    </tr>
                </thead>

                <tbody>${body}</tbody>

            </table>

        </div>
    `;
}


// Отображение сущностей администратора

async function showEntity(entity) {

    $("page-title").textContent = entities[entity].title;

    await loadRelations();

    currentRows = await api(`/api/${entity}`);

    const extraButton = entity === "subscriptions"
        ? `<button class="secondary"
                   onclick="updateExpired()">
               Проверить просроченные
           </button>`
        : "";

    $("content").innerHTML = `

        <div class="panel">

            <div class="toolbar">

                <input id="search"
                       placeholder="Поиск по таблице..."
                       oninput="filterRows()">

                <div class="toolbar-actions">

                    ${extraButton}

                    <button class="primary"
                            onclick="openEditor('${entity}')">
                        + Добавить
                    </button>

                </div>

            </div>

            <p id="row-count" class="muted">
                Всего записей: ${currentRows.length}
            </p>

            <div id="table-container">
                ${createTable(entity, currentRows)}
            </div>

        </div>
    `;
}


// Поиск по таблице

function filterRows() {

    const query = $("search").value.toLowerCase();

    const rows = currentRows.filter(row => {

        const values = Object.entries(row).map(
            ([key, value]) => displayValue(key, value)
        );

        return values.join(" ").toLowerCase().includes(query);
    });

    $("table-container").innerHTML =
        createTable(currentPage, rows);

    $("row-count").textContent =
        `Найдено записей: ${rows.length}`;
}


// Открытие формы добавления и редактирования

async function openEditor(entity, id = null) {

    editingEntity = entity;
    editingId = id;

    $("editor-error").textContent = "";

    try {

        const record = id !== null
            ? await api(`/api/${entity}/${id}`)
            : {};

        const config = entities[entity];

        $("editor-title").textContent =
            id === null ? "Добавление записи" : "Редактирование";

        const fields = [...config.fields];

        if (entity === "lessons" && id !== null) {

            fields.push([
                "status",
                "Статус",
                "select",
                ["SCHEDULED", "COMPLETED", "CANCELLED"]
            ]);
        }

        $("editor-fields").innerHTML = fields.map(field => {

            const [name, label, type, extra] = field;

            let value = record[name] ?? "";

            const required = (
                extra === "optional" || name === "group_id" &&
                entity === "students"
            ) ? "" : "required";

            if (type === "select") {

                const options = extra.map(option => `
                    <option value="${escapeHtml(option)}"
                        ${value === option ? "selected" : ""}>

                        ${escapeHtml(translations[option] || option)}

                    </option>
                `).join("");

                return `
                    <label>${label}</label>
                    <select name="${name}" ${required}>
                        ${options}
                    </select>
                `;
            }

            if (type === "relation") {

                const items = relations[extra] || [];

                const options = items.map(item => {

                    const title = item.name ||
                        `${item.first_name} ${item.last_name}`;

                    return `
                        <option value="${Number(item.id)}"
                            ${Number(value) === item.id
                                ? "selected" : ""}>

                            ${escapeHtml(title)}

                        </option>
                    `;
                }).join("");

                return `
                    <label>${label}</label>
                    <select name="${name}" ${required}>
                        <option value="">Не выбрано</option>
                        ${options}
                    </select>
                `;
            }

            if (type === "datetime-local" && value) {
                value = String(value).slice(0, 16);
            }

            const numeric = type === "number" || type === "decimal";

            const inputType = numeric ? "number" : type;

            const numericAttributes = numeric
                ? `min="${name === "price" ||
                          name === "experience_years" ? 0 : 1}"
                   step="${type === "decimal" ? "0.01" : "1"}"`
                : "";

            return `
                <label>${label}</label>

                <input name="${name}"
                       type="${inputType}"
                       value="${escapeHtml(value)}"
                       ${numericAttributes}
                       ${required}>
            `;

        }).join("");

        $("editor").showModal();

    } catch (error) {

        notify(error.message, true);
    }
}


function closeEditor() {

    if ($("editor").open) {
        $("editor").close();
    }
}


// Сохранение формы

$("editor-form").addEventListener("submit", async event => {

    event.preventDefault();

    const form = new FormData(event.target);
    const data = Object.fromEntries(form);

    const config = entities[editingEntity];

    for (const [name, label, type] of config.fields) {

        if (type === "number" || type === "relation") {

            data[name] = data[name] === ""
                ? null
                : Number(data[name]);

        } else if (type === "decimal") {

            data[name] = Number(data[name]);

        } else if (data[name] === "") {

            data[name] = null;
        }
    }

    try {

        const isNew = editingId === null;

        const url = `/api/${editingEntity}` +
            (isNew ? "" : `/${editingId}`);

        await api(
            url,
            isNew ? "POST" : "PUT",
            data
        );

        closeEditor();

        await openPage(editingEntity);

        notify(
            isNew
                ? "Запись успешно добавлена."
                : "Изменения успешно сохранены."
        );

    } catch (error) {

        $("editor-error").textContent = error.message;
    }
});


// Удаление записи

async function deleteRecord(entity, id) {

    if (!confirm("Вы действительно хотите удалить запись?")) {
        return;
    }

    try {

        await api(`/api/${entity}/${id}`, "DELETE");

        await openPage(entity);

        notify("Запись удалена.");

    } catch (error) {

        notify(error.message, true);
    }
}


// Списание занятия с абонемента

async function useLesson(id) {

    if (!confirm("Списать одно занятие с абонемента?")) {
        return;
    }

    try {

        await api(
            `/api/subscriptions/${id}/use-lesson`,
            "POST"
        );

        await openPage("subscriptions");

        notify("Занятие успешно списано.");

    } catch (error) {

        notify(error.message, true);
    }
}


// Обновление просроченных абонементов

async function updateExpired() {

    try {

        await api(
            "/api/subscriptions/update-expired",
            "POST"
        );

        await openPage("subscriptions");

        notify("Статусы абонементов обновлены.");

    } catch (error) {

        notify(error.message, true);
    }
}


// Личный кабинет ученика

function profileField(label, value) {

    return `
        <div class="profile-field">
            <span>${label}</span>
            <strong>${escapeHtml(value)}</strong>
        </div>
    `;
}


async function showStudentPage(page) {

    if (page === "profile") {

        $("page-title").textContent = "Мой профиль";

        const student = await api("/api/profile");

        $("content").innerHTML = `

            <div class="welcome">

                <h2>
                    Здравствуйте,
                    ${escapeHtml(student.first_name)}!
                </h2>

                <p>Ваш личный кабинет ученика English School.</p>

            </div>

            <div class="panel">

                <h3>Личные данные</h3>

                <div class="profile-grid">

                    ${profileField("Имя", student.first_name)}
                    ${profileField("Фамилия", student.last_name)}
                    ${profileField("Email", student.email)}
                    ${profileField("Телефон", student.phone)}
                    ${profileField("Уровень", student.english_level)}

                </div>

            </div>
        `;

    } else if (page === "my-group") {

        $("page-title").textContent = "Моя группа";

        const group = await api("/api/profile/group");

        if (!group) {

            $("content").innerHTML = `
                <div class="panel empty">
                    Вы пока не записаны в учебную группу.
                </div>
            `;

            return;
        }

        $("content").innerHTML = `

            <div class="panel">

                <h3>${escapeHtml(group.name)}</h3>

                <div class="profile-grid">

                    ${profileField("Уровень", group.english_level)}

                    ${profileField(
                        "Тип занятий",
                        translations[group.lesson_type]
                    )}

                    ${profileField("Аудитория", group.classroom)}

                    ${profileField(
                        "Вместимость группы",
                        group.max_students
                    )}

                </div>

            </div>
        `;

    } else if (page === "my-subscriptions") {

        $("page-title").textContent = "Мои абонементы";

        const subscriptions = await api(
            "/api/profile/subscriptions"
        );

        const cards = subscriptions.map(subscription => `

            <div class="panel">

                <h3>${escapeHtml(subscription.name)}</h3>

                <div class="profile-grid">

                    ${profileField(
                        "Всего занятий",
                        subscription.total_lessons
                    )}

                    ${profileField(
                        "Осталось занятий",
                        subscription.remaining_lessons
                    )}

                    ${profileField(
                        "Стоимость",
                        subscription.price + " ₽"
                    )}

                    ${profileField(
                        "Статус",
                        translations[subscription.status]
                    )}

                    ${profileField(
                        "Дата начала",
                        subscription.start_date
                    )}

                    ${profileField(
                        "Дата окончания",
                        subscription.end_date
                    )}

                </div>

                <progress
                    value="${Number(subscription.remaining_lessons)}"
                    max="${Number(subscription.total_lessons)}">
                </progress>

            </div>

        `).join("");

        $("content").innerHTML = cards ||
            '<div class="panel empty">Нет абонементов</div>';

    } else if (page === "my-lessons") {

        $("page-title").textContent = "Моё расписание";

        const lessons = await api("/api/profile/lessons");

        $("content").innerHTML = `

            <div class="panel">
                ${createTable("lessons", lessons, false)}
            </div>
        `;
    }
}


// Восстановление сессии после обновления страницы

if (token) {

    startApplication().catch(error => {

        clearSession();

        $("auth-message").textContent = error.message;
    });
}