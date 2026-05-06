// AI 简历修改助手 - 前端交互逻辑

document.addEventListener('DOMContentLoaded', function() {
    const modifyBtn = document.getElementById('modifyBtn');
    const copyBtn = document.getElementById('copyBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    const modifiedResume = document.getElementById('modifiedResume');
    const errorMessage = document.getElementById('errorMessage');
    const toast = document.getElementById('toast');

    // 修改简历按钮点击事件
    modifyBtn.addEventListener('click', async function() {
        const resume = document.getElementById('resume').value.trim();
        const jobDescription = document.getElementById('jobDescription').value.trim();
        const modificationType = document.querySelector('input[name="modificationType"]:checked').value;

        // 验证输入
        if (!resume) {
            showError('请输入简历内容');
            return;
        }

        // 显示加载状态
        setLoading(true);
        hideError();
        hideResult();

        try {
            const response = await fetch('/api/modify_resume', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    resume: resume,
                    job_description: jobDescription,
                    modification_type: modificationType
                })
            });

            const data = await response.json();

            if (data.success) {
                showResult(data.modified_resume);
            } else {
                showError(data.error || '修改失败，请重试');
            }
        } catch (error) {
            showError('网络请求失败，请检查网络连接');
            console.error('请求错误:', error);
        } finally {
            setLoading(false);
        }
    });

    // 复制按钮点击事件
    copyBtn.addEventListener('click', function() {
        const text = modifiedResume.textContent;
        navigator.clipboard.writeText(text).then(() => {
            showToast('已复制到剪贴板');
        }).catch(() => {
            // 降级方案
            const textarea = document.createElement('textarea');
            textarea.value = text;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            showToast('已复制到剪贴板');
        });
    });

    // 下载按钮点击事件
    downloadBtn.addEventListener('click', function() {
        const text = modifiedResume.textContent;
        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `优化后的简历_${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        showToast('文件已下载');
    });

    // 显示加载状态
    function setLoading(isLoading) {
        const btnText = modifyBtn.querySelector('.btn-text');
        const btnLoading = modifyBtn.querySelector('.btn-loading');
        
        if (isLoading) {
            modifyBtn.disabled = true;
            btnText.style.display = 'none';
            btnLoading.style.display = 'inline';
        } else {
            modifyBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';
        }
    }

    // 显示结果
    function showResult(content) {
        modifiedResume.textContent = content;
        resultSection.style.display = 'block';
        // 滚动到结果区域
        setTimeout(() => {
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    // 隐藏结果
    function hideResult() {
        resultSection.style.display = 'none';
    }

    // 显示错误
    function showError(message) {
        errorMessage.textContent = message;
        errorSection.style.display = 'block';
    }

    // 隐藏错误
    function hideError() {
        errorSection.style.display = 'none';
    }

    // 显示提示消息
    function showToast(message) {
        toast.textContent = message;
        toast.style.display = 'block';
        
        setTimeout(() => {
            toast.style.display = 'none';
        }, 3000);
    }

    // 页面加载时检查服务状态
    checkServiceHealth();

    async function checkServiceHealth() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            if (data.status !== 'ok') {
                console.warn('服务状态异常:', data);
            }
        } catch (error) {
            console.error('无法连接到服务:', error);
        }
    }
});
