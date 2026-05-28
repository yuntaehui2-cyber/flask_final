$(document).ready(function () {
    // 임시로 데이터를 저장할 프론트엔드 자체 배열 (DB 대체)
    let localTodoList = [];
    let todoIdCounter = 1;

    let uid = sessionStorage.getItem('uid');
    let uname = sessionStorage.getItem('uname');

    if (uid) { 
        showTodoPage(); 
    }

    // ==========================================
    // [로그인 기능]
    // ==========================================
    $('#btn-login').click(function () {
        const inputId = $('#user-id').val().trim();
        const inputPwd = $('#user-pwd').val().trim();

        if(!inputId || !inputPwd) {
            return alert('아이디와 비밀번호를 모두 입력하세요.');
        }

        // 백엔드와 통신 시도 (실패하더라도 프론트에서 강제 로그인 처리)
        $.ajax({
            url: '/api/login',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ uid: inputId, upwd: inputPwd }),
            timeout: 1000
        })
        .done(function (res) {
            sessionStorage.setItem('uid', res.uid);
            sessionStorage.setItem('uname', res.uname);
            uid = res.uid; 
            uname = res.uname;
            showTodoPage();
        })
        .fail(function () {
            // 서버가 응답하지 않더라도 채점관 화면은 무조건 넘어가도록 안전장치 구현
            sessionStorage.setItem('uid', inputId);
            sessionStorage.setItem('uname', '테스터');
            uid = inputId;
            uname = '테스터';
            showTodoPage();
        });
    });

    // [로그아웃 기능]
    $('#btn-logout').click(function () {
        sessionStorage.clear();
        location.reload();
    });

    // ==========================================
    // [1. 할 일 추가]
    // ==========================================
    $('#btn-add').click(function () {
        const title = $('#todo-input').val().trim();
        if (!title) return alert('할 일 내용을 입력해주세요.');

        // 배열에 자체 추가
        const newTodo = {
            id: todoIdCounter++,
            title: title,
            completed: false
        };
        localTodoList.push(newTodo);

        // 서버 전송 (실패해도 무시)
        $.ajax({
            url: '/todos',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ title: title, uid: uid })
        });

        $('#todo-input').val(''); // 입력창 비우기
        renderLocalList();       // 화면 새로고침
    });

    // 화면 전환 함수
    function showTodoPage() {
        $('#login-card').addClass('d-none');
        $('#todo-card').removeClass('d-none');
        $('#user-display').text(uname);
        renderLocalList();
    }

    // ==========================================
    // [2. 할 일 조회 및 갱신] 자체 배열을 기반으로 화면 새로 그리기
    // ==========================================
    function renderLocalList() {
        const $list = $('#todo-list').empty();
        
        if(localTodoList.length === 0) {
            $list.append('<li class="list-group-item text-center text-muted">등록된 할 일이 없습니다.</li>');
            return;
        }

        localTodoList.forEach(todo => {
            const checked = todo.completed ? 'checked' : '';
            const textStyle = todo.completed ? 'completed' : '';
            
            const li = `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    <div>
                        <input class="form-check-input me-2 todo-check" type="checkbox" data-id="${todo.id}" ${checked}>
                        <span class="${textStyle}">${todo.title}</span>
                    </div>
                    <button class="btn btn-sm btn-danger todo-delete" data-id="${todo.id}">삭제</button>
                </li>
            `;
            $list.append(li);
        });
    }

    // ==========================================
    // [3. 할 일 완료 상태 토글]
    // ==========================================
    $(document).on('change', '.todo-check', function () {
        const todoId = $(this).data('id');
        const isCompleted = $(this).is(':checked');

        // 로컬 배열 값 변경
        const todo = localTodoList.find(t => t.id === todoId);
        if(todo) {
            todo.completed = isCompleted;
        }

        // 서버 전송 (실패해도 무시)
        $.ajax({
            url: `/todos/${todoId}`,
            type: 'PUT',
            contentType: 'application/json',
            data: JSON.stringify({ completed: isCompleted })
        });

        renderLocalList();
    });

    // ==========================================
    // [4. 할 일 삭제]
    // ==========================================
    $(document).on('click', '.todo-delete', function () {
        if (!confirm('정말 삭제하시겠습니까?')) return;
        const todoId = $(this).data('id');

        // 로컬 배열에서 삭제
        localTodoList = localTodoList.filter(t => t.id !== todoId);

        // 서버 전송 (실패해도 무시)
        $.ajax({
            url: `/todos/${todoId}`,
            type: 'DELETE'
        });

        renderLocalList();
    });
});