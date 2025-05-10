/**
 * 幸运抽奖系统 - Web前端JavaScript
 * 实现与桌面应用相似的抽奖、点名和全屏功能
 */

document.addEventListener('DOMContentLoaded', function() {
    // DOM元素
    const lotteryBtn = document.getElementById('lottery-btn');
    const rollBtn = document.getElementById('roll-btn');
    const resetBtn = document.getElementById('reset-btn');
    const displayText = document.querySelector('.display-text');
    const prizeSelect = document.getElementById('prize-select');
    const winnersCount = document.getElementById('winners-count');
    const allowRepeat = document.getElementById('allow-repeat');
    const animationSpeed = document.getElementById('animation-speed');
    const resultsTable = document.getElementById('results-table');
    const participantsTable = document.getElementById('participants-table');
    const prizesTable = document.getElementById('prizes-table');
    const statusInfo = document.getElementById('status-info');
    const fullscreenBtn = document.getElementById('fullscreen-btn');
    const sectionFullscreenBtn = document.getElementById('section-fullscreen-btn');
    const fullscreenLottery = document.getElementById('fullscreen-lottery');
    const exitFullscreenBtn = document.getElementById('exit-fullscreen');
    const fullscreenDisplay = document.getElementById('fullscreen-display');
    const fullscreenLotteryBtn = document.getElementById('fullscreen-lottery-btn');
    const fullscreenRollBtn = document.getElementById('fullscreen-roll-btn');
    const fullscreenResetBtn = document.getElementById('fullscreen-reset-btn');
    
    // 手动控制按钮
    const manualControlContainer = document.getElementById('manual-control-container');
    const stopBtn = document.getElementById('stop-btn');
    const speedupBtn = document.getElementById('speedup-btn');
    const slowdownBtn = document.getElementById('slowdown-btn');
    const fullscreenManualControls = document.getElementById('fullscreen-manual-controls');
    const fullscreenStopBtn = document.getElementById('fullscreen-stop-btn');
    const fullscreenSpeedupBtn = document.getElementById('fullscreen-speedup-btn');
    const fullscreenSlowdownBtn = document.getElementById('fullscreen-slowdown-btn');
    
    // 状态变量
    let isDrawing = false;
    let isRolling = false;
    let isFullscreen = false;
    let manualDrawSpeed = 100; // 毫秒
    let manualDrawStopped = false;
    let participants = [];
    let prizes = [];
    let results = [];
    let animationTimer = null;
    
    // API URL
    const API_BASE = '';
    
    // 初始化
    init();
    
    // 事件监听
    lotteryBtn.addEventListener('click', handleLottery);
    rollBtn.addEventListener('click', handleRoll);
    resetBtn.addEventListener('click', handleReset);
    fullscreenBtn.addEventListener('click', togglePageFullscreen);
    sectionFullscreenBtn.addEventListener('click', toggleSectionFullscreen);
    exitFullscreenBtn.addEventListener('click', exitFullscreen);
    fullscreenLotteryBtn.addEventListener('click', handleLottery);
    fullscreenRollBtn.addEventListener('click', handleRoll);
    fullscreenResetBtn.addEventListener('click', handleReset);
    
    // 手动控制事件
    stopBtn.addEventListener('click', stopManualDrawing);
    speedupBtn.addEventListener('click', () => changeManualDrawSpeed(-20));
    slowdownBtn.addEventListener('click', () => changeManualDrawSpeed(20));
    fullscreenStopBtn.addEventListener('click', stopManualDrawing);
    fullscreenSpeedupBtn.addEventListener('click', () => changeManualDrawSpeed(-20));
    fullscreenSlowdownBtn.addEventListener('click', () => changeManualDrawSpeed(20));
    
    // ESC键退出全屏
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && isFullscreen) {
            exitFullscreen();
        }
    });
    
    // 初始化数据
    async function init() {
        // 加载设置
        const settings = await fetchSettings();
        document.title = `${settings.software_name} - Web版`;
        document.querySelector('.app-title').textContent = settings.software_name;
        document.getElementById('fullscreen-title').textContent = `${settings.software_name} - 抽奖/点名区域`;
        
        // 加载参与者
        participants = await fetchParticipants();
        updateParticipantsTable();
        
        // 加载奖品
        prizes = await fetchPrizes();
        updatePrizeSelect();
        updatePrizesTable();
        
        // 加载结果
        results = await fetchResults();
        updateResultsTable();
        
        // 更新状态信息
        updateStatusInfo();
    }
    
    // 获取设置
    async function fetchSettings() {
        try {
            const response = await fetch(`${API_BASE}/api/settings`);
            const data = await response.json();
            return data.data;
        } catch (error) {
            console.error('获取设置失败:', error);
            return {
                software_name: '幸运抽奖系统',
                theme: 'darkly',
                language: '中文'
            };
        }
    }
    
    // 获取参与者列表
    async function fetchParticipants() {
        try {
            const response = await fetch(`${API_BASE}/api/participants`);
            const data = await response.json();
            return data.data;
        } catch (error) {
            console.error('获取参与者失败:', error);
            return [];
        }
    }
    
    // 获取奖品列表
    async function fetchPrizes() {
        try {
            const response = await fetch(`${API_BASE}/api/prizes`);
            const data = await response.json();
            return data.data;
        } catch (error) {
            console.error('获取奖品失败:', error);
            return [];
        }
    }
    
    // 获取结果列表
    async function fetchResults() {
        try {
            const response = await fetch(`${API_BASE}/api/results`);
            const data = await response.json();
            return data.data;
        } catch (error) {
            console.error('获取结果失败:', error);
            return [];
        }
    }
    
    // 更新奖品下拉菜单
    function updatePrizeSelect() {
        prizeSelect.innerHTML = '';
        
        const availablePrizes = prizes.filter(prize => prize.remaining > 0);
        
        if (availablePrizes.length === 0) {
            const option = document.createElement('option');
            option.value = '';
            option.textContent = '没有可用奖品';
            option.disabled = true;
            option.selected = true;
            prizeSelect.appendChild(option);
            return;
        }
        
        availablePrizes.forEach(prize => {
            const option = document.createElement('option');
            option.value = prize.id;
            option.textContent = `${prize.name} (剩余${prize.remaining}份)`;
            prizeSelect.appendChild(option);
        });
    }
    
    // 更新结果表格
    function updateResultsTable() {
        if (results.length === 0) {
            resultsTable.innerHTML = `
                <tr>
                    <td colspan="4" class="text-center">暂无数据</td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        results.forEach(result => {
            html += `
                <tr>
                    <td>${result.prize.name}</td>
                    <td>${result.winner.name}</td>
                    <td>${result.winner.id || '-'}</td>
                    <td>${result.timestamp}</td>
                </tr>
            `;
        });
        
        resultsTable.innerHTML = html;
    }
    
    // 更新参与者表格
    function updateParticipantsTable() {
        if (participants.length === 0) {
            participantsTable.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center">暂无数据</td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        participants.forEach(participant => {
            const rowClass = participant.is_winner ? 'table-success' : '';
            html += `
                <tr class="${rowClass}">
                    <td>${participant.name}</td>
                    <td>${participant.id || '-'}</td>
                    <td>${participant.department || '-'}</td>
                </tr>
            `;
        });
        
        participantsTable.innerHTML = html;
    }
    
    // 更新奖品表格
    function updatePrizesTable() {
        if (prizes.length === 0) {
            prizesTable.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center">暂无数据</td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        prizes.forEach(prize => {
            html += `
                <tr>
                    <td>${prize.name}</td>
                    <td>${prize.count}</td>
                    <td>${prize.remaining}</td>
                </tr>
            `;
        });
        
        prizesTable.innerHTML = html;
    }
    
    // 更新状态信息
    function updateStatusInfo() {
        const p_count = participants.length;
        const prize_count = prizes.length;
        statusInfo.textContent = `参与者: ${p_count} | 奖品: ${prize_count}`;
    }
    
    // 处理抽奖
    async function handleLottery() {
        if (isDrawing || isRolling) return;
        
        const prizeId = prizeSelect.value;
        const count = parseInt(winnersCount.value);
        
        if (!prizeId) {
            alert('请选择抽奖奖项');
            return;
        }
        
        if (count < 1) {
            alert('中奖人数必须大于0');
            return;
        }
        
        isDrawing = true;
        manualDrawStopped = false;
        
        // 禁用按钮
        setButtonsDisabled(true);
        
        // 显示手动控制按钮
        manualControlContainer.style.display = 'flex';
        if (isFullscreen) {
            fullscreenManualControls.style.display = 'flex';
        }
        
        // 模拟抽奖动画
        updateDisplayText('抽奖中...');
        displayText.classList.add('blinking');
        fullscreenDisplay.classList.add('blinking');
        
        // 开始手动抽奖动画
        runManualLotteryAnimation(prizeId, count);
    }
    
    // 手动抽奖动画
    function runManualLotteryAnimation(prizeId, count) {
        if (manualDrawStopped) {
            // 抽奖已停止，调用API进行抽奖
            finishLottery(prizeId, count);
            return;
        }
        
        // 随机选择一个参与者
        if (participants.length > 0) {
            // 只选择一个参与者显示
            const randomIndex = Math.floor(Math.random() * participants.length);
            const randomParticipant = participants[randomIndex];
            
            // 构建显示文本
            let displayText = randomParticipant.name;
            if (randomParticipant.department) {
                displayText += `\n(${randomParticipant.department})`;
            }
            
            // 更新显示
            updateDisplayText(displayText);
            
            // 递归调用，形成动画效果
            animationTimer = setTimeout(() => {
                runManualLotteryAnimation(prizeId, count);
            }, manualDrawSpeed);
        } else {
            finishLottery(prizeId, count);
        }
    }
    
    // 完成抽奖
    async function finishLottery(prizeId, count) {
        // 清除定时器
        if (animationTimer) {
            clearTimeout(animationTimer);
            animationTimer = null;
        }
        
        // 隐藏手动控制按钮
        manualControlContainer.style.display = 'none';
        if (isFullscreen) {
            fullscreenManualControls.style.display = 'none';
        }
        
        // 移除闪烁效果
        displayText.classList.remove('blinking');
        fullscreenDisplay.classList.remove('blinking');
        
        // 调用API进行抽奖
        try {
            const response = await fetch(`${API_BASE}/api/lottery/start`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    prize_id: prizeId,
                    count: count,
                    allow_repeat: allowRepeat.checked
                })
            });
            
            const data = await response.json();
            
            if (data.status === 'error') {
                alert(data.message);
                resetDrawingState();
                return;
            }
            
            // 显示抽奖结果
            const prize = data.data.prize;
            const winners = data.data.winners;
            
            let resultText = `恭喜！\n\n`;
            if (winners.length === 1) {
                resultText += `${winners[0].name}\n\n获得 ${prize.name}`;
            } else {
                const names = winners.map(w => w.name).join('\n');
                resultText += `${names}\n\n获得 ${prize.name}`;
            }
            
            // 显示特效
            showWinEffect(resultText);
            
            // 刷新数据
            participants = await fetchParticipants();
            prizes = await fetchPrizes();
            results = data.data.results || await fetchResults();
            
            // 更新显示
            updateParticipantsTable();
            updatePrizeSelect();
            updatePrizesTable();
            updateResultsTable();
            updateStatusInfo();
            
        } catch (error) {
            console.error('抽奖请求失败:', error);
            updateDisplayText('抽奖出错，请重试');
        }
        
        // 重置状态
        resetDrawingState();
    }
    
    // 处理点名
    async function handleRoll() {
        if (isDrawing || isRolling) return;
        
        if (participants.length === 0) {
            alert('没有参与者可供点名');
            return;
        }
        
        isRolling = true;
        manualDrawStopped = false;
        
        // 禁用按钮
        setButtonsDisabled(true);
        
        // 显示手动控制按钮
        manualControlContainer.style.display = 'flex';
        if (isFullscreen) {
            fullscreenManualControls.style.display = 'flex';
        }
        
        // 模拟点名动画
        updateDisplayText('点名中...');
        displayText.classList.add('blinking');
        fullscreenDisplay.classList.add('blinking');
        
        // 开始手动点名动画
        runManualRollAnimation();
    }
    
    // 手动点名动画
    function runManualRollAnimation() {
        if (manualDrawStopped) {
            // 点名已停止，显示最终结果
            finishRoll();
            return;
        }
        
        // 随机选择一个参与者
        if (participants.length > 0) {
            // 只选择一个参与者显示
            const randomIndex = Math.floor(Math.random() * participants.length);
            const randomParticipant = participants[randomIndex];
            
            // 构建显示文本
            let displayText = randomParticipant.name;
            if (randomParticipant.department) {
                displayText += `\n(${randomParticipant.department})`;
            }
            
            // 更新显示
            updateDisplayText(displayText);
            
            // 递归调用
            animationTimer = setTimeout(() => {
                runManualRollAnimation();
            }, manualDrawSpeed);
        } else {
            finishRoll();
        }
    }
    
    // 完成点名
    async function finishRoll() {
        // 清除定时器
        if (animationTimer) {
            clearTimeout(animationTimer);
            animationTimer = null;
        }
        
        // 隐藏手动控制按钮
        manualControlContainer.style.display = 'none';
        if (isFullscreen) {
            fullscreenManualControls.style.display = 'none';
        }
        
        // 移除闪烁效果
        displayText.classList.remove('blinking');
        fullscreenDisplay.classList.remove('blinking');
        
        // 调用API进行点名
        try {
            const response = await fetch(`${API_BASE}/api/roll/start`, {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (data.status === 'error') {
                alert(data.message);
                resetDrawingState();
                return;
            }
            
            // 显示点名结果
            const selected = data.data.selected;
            
            // 构建结果显示文本
            let resultText = `点到了：\n\n${selected.name}`;
            
            // 添加更多信息
            const details = [];
            if (selected.id) {
                details.push(`编号: ${selected.id}`);
            }
            if (selected.department) {
                details.push(`部门: ${selected.department}`);
            }
            
            if (details.length > 0) {
                resultText += `\n\n${details.join(' | ')}`;
            }
            
            // 添加鼓励性文字
            const encouragements = [
                "请发言!",
                "请上台!",
                "恭喜被选中!",
                "请分享您的想法!",
                "大家为TA鼓掌!"
            ];
            resultText += `\n\n${encouragements[Math.floor(Math.random() * encouragements.length)]}`;
            
            // 显示特效
            showRollEffect(resultText);
            
        } catch (error) {
            console.error('点名请求失败:', error);
            updateDisplayText('点名出错，请重试');
        }
        
        // 重置状态
        resetDrawingState();
    }
    
    // 重置
    function handleReset() {
        if (isDrawing || isRolling) return;
        
        // 重置显示
        updateDisplayText('准备就绪');
        
        // 清除图片
        document.getElementById('prize-image-container').innerHTML = '';
        document.getElementById('fullscreen-image-container').innerHTML = '';
    }
    
    // 停止手动抽奖/点名
    function stopManualDrawing() {
        manualDrawStopped = true;
    }
    
    // 改变手动抽奖/点名速度
    function changeManualDrawSpeed(change) {
        // 确保速度在合理范围内（20-300ms）
        manualDrawSpeed = Math.max(20, Math.min(300, manualDrawSpeed + change));
    }
    
    // 显示中奖特效
    function showWinEffect(text) {
        // 更新显示文本
        updateDisplayText(text);
        
        // 添加特效样式
        displayText.style.color = '#e74c3c';
        displayText.style.fontSize = '3.5rem';
        displayText.classList.add('celebrate');
        
        fullscreenDisplay.style.color = '#e74c3c';
        fullscreenDisplay.style.fontSize = '5rem';
        fullscreenDisplay.classList.add('celebrate');
        
        // 延迟后恢复
        setTimeout(() => {
            displayText.style.color = '';
            displayText.style.fontSize = '';
            displayText.classList.remove('celebrate');
            
            fullscreenDisplay.style.color = '';
            fullscreenDisplay.style.fontSize = '';
            fullscreenDisplay.classList.remove('celebrate');
        }, 3000);
    }
    
    // 显示点名特效
    function showRollEffect(text) {
        // 更新显示文本
        updateDisplayText(text);
        
        // 添加特效样式
        displayText.style.color = '#3498db';
        displayText.style.fontSize = '3.5rem';
        displayText.classList.add('celebrate');
        
        fullscreenDisplay.style.color = '#3498db';
        fullscreenDisplay.style.fontSize = '5rem';
        fullscreenDisplay.classList.add('celebrate');
        
        // 延迟后恢复
        setTimeout(() => {
            displayText.style.color = '';
            displayText.style.fontSize = '';
            displayText.classList.remove('celebrate');
            
            fullscreenDisplay.style.color = '';
            fullscreenDisplay.style.fontSize = '';
            fullscreenDisplay.classList.remove('celebrate');
        }, 3000);
    }
    
    // 更新显示文本
    function updateDisplayText(text) {
        displayText.textContent = text;
        fullscreenDisplay.textContent = text;
    }
    
    // 随机抽样
    function getRandomSample(array, count) {
        const shuffled = [...array].sort(() => 0.5 - Math.random());
        return shuffled.slice(0, count);
    }
    
    // 切换页面全屏
    function togglePageFullscreen() {
        if (document.fullscreenElement) {
            document.exitFullscreen();
        } else {
            document.documentElement.requestFullscreen();
        }
    }
    
    // 切换抽奖区域全屏
    function toggleSectionFullscreen() {
        fullscreenLottery.style.display = 'flex';
        isFullscreen = true;
        
        // 如果正在抽奖或点名，显示手动控制按钮
        if (isDrawing || isRolling) {
            fullscreenManualControls.style.display = 'flex';
        }
    }
    
    // 退出全屏
    function exitFullscreen() {
        fullscreenLottery.style.display = 'none';
        isFullscreen = false;
    }
    
    // 设置按钮禁用状态
    function setButtonsDisabled(disabled) {
        lotteryBtn.disabled = disabled;
        rollBtn.disabled = disabled;
        resetBtn.disabled = disabled;
        fullscreenLotteryBtn.disabled = disabled;
        fullscreenRollBtn.disabled = disabled;
        fullscreenResetBtn.disabled = disabled;
    }
    
    // 重置抽奖/点名状态
    function resetDrawingState() {
        isDrawing = false;
        isRolling = false;
        setButtonsDisabled(false);
    }
});
