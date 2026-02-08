/**
 * 数字炸弹 - 在线对战前端
 */

const screens = {
  welcome: document.getElementById('welcome'),
  lobby: document.getElementById('lobby'),
  waiting: document.getElementById('waiting'),
  setup: document.getElementById('setup'),
  'waiting-setup': document.getElementById('waiting-setup'),
  game: document.getElementById('game'),
  victory: document.getElementById('victory'),
};

function showScreen(id) {
  Object.values(screens).forEach((s) => s?.classList.remove('active'));
  const screen = screens[id];
  if (screen) screen.classList.add('active');
}

function isValidNumber(str) {
  return /^\d{4}$/.test(str);
}

// 本地状态
let roomId = '';
let playerId = '';
let playerName = '';
let socket = null;
// 我的猜测中每位数字的标记：{ "回合索引-位索引": "wrong"|"correct"|"maybe" }
let digitMarks = {};

function getSocket() {
  if (!socket) {
    socket = io(window.location.origin, { path: '/socket.io' });
  }
  return socket;
}

function setLobbyError(msg) {
  const el = document.getElementById('error-lobby');
  if (el) el.textContent = msg;
}

function setLobbyStatus(msg, isError = false) {
  const el = document.getElementById('connection-status');
  if (el) {
    el.textContent = msg;
    el.className = 'connection-status' + (isError ? ' error' : '');
    el.style.display = 'block';
  }
}

function setupSocketHandlers() {
  const s = getSocket();

  s.on('connect', () => {
    setLobbyStatus('已连接服务器');
    const btnCreate = document.getElementById('btn-create');
    const btnJoin = document.getElementById('btn-join');
    if (btnCreate) btnCreate.disabled = false;
    if (btnJoin) btnJoin.disabled = false;
  });

  s.on('connect_error', (err) => {
    setLobbyStatus('无法连接服务器，请先运行 python app.py 或 python server.py，再访问 http://localhost:5000', true);
    const btnCreate = document.getElementById('btn-create');
    const btnJoin = document.getElementById('btn-join');
    if (btnCreate) btnCreate.disabled = true;
    if (btnJoin) btnJoin.disabled = true;
  });

  s.on('room_created', (data) => {
    roomId = data.roomId;
    playerId = data.playerId;
    playerName = data.playerName;
    document.getElementById('room-code-display').textContent = roomId;
    showScreen('waiting');
    setLobbyError('');
  });

  s.on('room_joined', (data) => {
    roomId = data.roomId;
    playerId = data.playerId;
    playerName = data.playerName;
    setLobbyError('');
  });

  s.on('game_state', (state) => {
    if (!state) return;
    handleGameState(state);
  });

  s.on('error', (data) => {
    const msg = data?.message || '出错了';
    if (screens.lobby?.classList.contains('active')) {
      document.getElementById('error-lobby').textContent = msg;
    } else if (screens.setup?.classList.contains('active')) {
      document.getElementById('error-setup').textContent = msg;
    } else if (screens.game?.classList.contains('active')) {
      document.getElementById('error-guess').textContent = msg;
    }
  });
}

function handleGameState(state) {
  const phase = state.phase;

  if (phase === 'waiting') {
    showScreen('waiting');
  } else if (phase === 'setup_a') {
    if (state.playerId === 'A') {
      document.getElementById('setup-title').textContent = `${state.playerName} 设定题目`;
      document.getElementById('target-input').value = '';
      document.getElementById('error-setup').textContent = '';
      showScreen('setup');
    } else {
      showScreen('waiting-setup');
    }
  } else if (phase === 'setup_b') {
    if (state.playerId === 'B') {
      document.getElementById('setup-title').textContent = `${state.playerName} 设定题目`;
      document.getElementById('target-input').value = '';
      document.getElementById('error-setup').textContent = '';
      showScreen('setup');
    } else {
      showScreen('waiting-setup');
    }
  } else if (phase === 'playing' || phase === 'ended') {
    renderGameView(state);
    if (phase === 'ended') {
      showVictory(state);
    } else {
      showScreen('game');
    }
  }
}

function renderGameView(state) {
  const isMyTurn = state.currentTurn === state.playerId;

  document.getElementById('current-player-label').textContent =
    `${state.playerName} vs ${state.opponentName}`;
  document.getElementById('round-label').textContent = `第 ${state.round} 回合`;
  document.getElementById('my-target-display').textContent = state.myTarget;

  const myList = document.getElementById('my-guesses-list');
  myList.innerHTML = state.myGuesses
    .map((r, i) => {
      const win = r.correct === 4;
      const digits = [...r.guess];
      const digitsHtml = digits
        .map(
          (d, di) => {
            const key = `${i}-${di}`;
            const mark = digitMarks[key] || '';
            const markClass = mark ? ` digit-mark-${mark}` : '';
            return `<div class="digit-cell">
              <span class="digit-num">${d}</span>
              <select class="digit-mark${markClass}" data-key="${key}" title="标记该位">
                <option value="" ${!mark ? 'selected' : ''}>—</option>
                <option value="wrong" ${mark === 'wrong' ? 'selected' : ''}>✗ 错误</option>
                <option value="correct" ${mark === 'correct' ? 'selected' : ''}>✓ 正确</option>
                <option value="maybe" ${mark === 'maybe' ? 'selected' : ''}>? 可能</option>
              </select>
            </div>`;
          }
        )
        .join('');
      return `<div class="guess-record guess-record-my ${win ? 'win' : ''}">
        <div class="guess-record-header">
          <span class="guess-round">第${i + 1}回合</span>
          <span class="guess-result">${win ? '恭喜你获得胜利！' : `正确数目：${r.correct}`}</span>
        </div>
        <div class="guess-digits-row">
          ${digitsHtml}
          <div class="digit-cell digit-cell-batch">
            <span class="digit-num digit-num-batch">全部</span>
            <select class="digit-mark digit-mark-batch" data-row="${i}" title="整行统一标记">
              <option value="">—</option>
              <option value="wrong">✗ 错误</option>
              <option value="correct">✓ 正确</option>
              <option value="maybe">? 可能</option>
            </select>
          </div>
        </div>
      </div>`;
    })
    .join('');

  myList.querySelectorAll('.digit-mark:not(.digit-mark-batch)').forEach((sel) => {
    sel.addEventListener('change', (e) => {
      const key = e.target.dataset.key;
      const val = e.target.value;
      digitMarks[key] = val || undefined;
      e.target.className = 'digit-mark' + (val ? ' digit-mark-' + val : '');
    });
  });

  myList.querySelectorAll('.digit-mark-batch').forEach((sel) => {
    sel.addEventListener('change', (e) => {
      const row = parseInt(e.target.dataset.row, 10);
      const val = e.target.value;
      for (let di = 0; di < 4; di++) {
        const key = `${row}-${di}`;
        digitMarks[key] = val || undefined;
        const cellSelect = myList.querySelector(`.digit-mark[data-key="${key}"]`);
        if (cellSelect) {
          cellSelect.value = val;
          cellSelect.className = 'digit-mark' + (val ? ' digit-mark-' + val : '');
        }
      }
    });
  });

  const oppList = document.getElementById('opponent-guesses-list');
  oppList.innerHTML = state.opponentGuesses
    .map((r, i) => `<div class="guess-record guess-record-opp">
      <div class="guess-record-header">
        <span class="guess-round">第${i + 1}回合</span>
        <span class="guess-result">正确${r.correct}个</span>
      </div>
      <div class="opp-guess-digits">${[...r.guess].map((d) => `<span class="digit-num digit-num-opp">${d}</span>`).join('')}</div>
    </div>`)
    .join('');

  const inputArea = document.getElementById('guess-input-area');
  const waitingTurn = document.getElementById('waiting-turn');
  if (state.phase === 'ended') {
    inputArea.style.display = 'none';
    waitingTurn.style.display = 'none';
  } else if (isMyTurn) {
    inputArea.style.display = 'flex';
    waitingTurn.style.display = 'none';
    document.getElementById('guess-input').value = '';
    document.getElementById('guess-input').focus();
  } else {
    inputArea.style.display = 'none';
    waitingTurn.style.display = 'block';
  }
  document.getElementById('error-guess').textContent = '';
}

function showVictory(state) {
  showScreen('victory');
  const winnerId = state.winner;
  const winnerName = winnerId === 'A' ? state.playerName : state.opponentName;
  if (winnerId === state.playerId) {
    document.getElementById('winner-text').textContent = '🎉 恭喜你获得胜利！';
    document.getElementById('victory-detail').textContent = `你猜中了对方的数字`;
  } else {
    document.getElementById('winner-text').textContent = `😅 ${winnerName} 获胜了`;
    document.getElementById('victory-detail').textContent = `对方先猜中了你的数字`;
  }
}

// 事件绑定
document.getElementById('btn-start').addEventListener('click', () => {
  showScreen('lobby');
  document.getElementById('player-name').value = '';
  document.getElementById('room-code').value = '';
  setLobbyError('');
  const statusEl = document.getElementById('connection-status');
  if (statusEl) {
    statusEl.textContent = '正在连接...';
    statusEl.className = 'connection-status';
    statusEl.style.display = 'block';
  }
  document.getElementById('btn-create').disabled = true;
  document.getElementById('btn-join').disabled = true;
  setupSocketHandlers();
});

document.getElementById('btn-create').addEventListener('click', () => {
  const name = document.getElementById('player-name').value.trim() || '玩家1';
  setLobbyError('');
  const s = getSocket();
  if (!s.connected) {
    setLobbyError('正在连接服务器，请稍候...');
    return;
  }
  s.emit('create_room', { name });
});

document.getElementById('btn-join').addEventListener('click', () => {
  const name = document.getElementById('player-name').value.trim() || '玩家2';
  const code = document.getElementById('room-code').value.trim().toUpperCase();
  if (!code) {
    setLobbyError('请输入房间号');
    return;
  }
  setLobbyError('');
  const s = getSocket();
  if (!s.connected) {
    setLobbyError('正在连接服务器，请稍候...');
    return;
  }
  s.emit('join_room', { roomId: code, name });
});

document.getElementById('btn-set-target').addEventListener('click', () => {
  const val = document.getElementById('target-input').value.trim();
  const errEl = document.getElementById('error-setup');

  if (!isValidNumber(val)) {
    errEl.textContent = '请输入恰好 4 位数字';
    return;
  }
  errEl.textContent = '';
  getSocket().emit('set_target', {
    roomId,
    playerId,
    target: val,
  });
});

document.getElementById('btn-submit-guess').addEventListener('click', () => {
  const guess = document.getElementById('guess-input').value.trim();
  const errEl = document.getElementById('error-guess');

  if (!isValidNumber(guess)) {
    errEl.textContent = '请输入恰好 4 位数字';
    return;
  }
  errEl.textContent = '';
  getSocket().emit('submit_guess', {
    roomId,
    playerId,
    guess,
  });
});

document.getElementById('guess-input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') {
    document.getElementById('btn-submit-guess').click();
  }
});

document.getElementById('btn-restart').addEventListener('click', () => {
  if (roomId && playerId) {
    digitMarks = {};
    getSocket().emit('rematch', { roomId });
  } else {
    roomId = '';
    playerId = '';
    digitMarks = {};
    showScreen('welcome');
  }
});
