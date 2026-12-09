/**
 * 유틸리티 함수 모음
 */

const utils = {
    showAlert(message, type = 'info', title = '알림') {
        const modal = document.getElementById('alert-modal');
        const iconEl = document.getElementById('alert-modal-icon');
        const titleEl = document.getElementById('alert-modal-title');
        const messageEl = document.getElementById('alert-modal-message');
        const closeBtn = document.getElementById('alert-modal-close-btn');

        if (!modal) {
            alert(message);
            return;
        }

        titleEl.innerText = title;
        messageEl.innerText = message;
        
        // 아이콘 설정
        iconEl.className = 'modal-icon ' + type;
        if (type === 'error') iconEl.innerText = '⚠️';
        else if (type === 'success') iconEl.innerText = '✅';
        else iconEl.innerText = 'ℹ️';

        modal.classList.add('show');

        return new Promise((resolve) => {
            closeBtn.onclick = () => {
                modal.classList.remove('show');
                resolve();
            };
            // 모달 바깥 클릭 시 닫기
            modal.onclick = (e) => {
                if (e.target === modal) {
                    modal.classList.remove('show');
                    resolve();
                }
            };
        });
    },

    // [day08] 서버(DB)는 시간대 표시 없이 UTC 시간을 준다 (예: "2026-12-09T06:00:21")
    // 그대로 new Date() 하면 브라우저가 한국 시간으로 착각해서 9시간 늦게 보이므로, UTC(Z)로 읽게 한 뒤 한국 시간으로 표시
    formatDateTime(value) {
        if (!value) return '';
        const hasZone = /Z$|[+-]\d{2}:\d{2}$/.test(value);
        return new Date(hasZone ? value : value + 'Z').toLocaleString('ko-KR');
    },

    formatPhoneNumber(value) {
        if (!value) return value;
        const phoneNumber = value.replace(/[^\d]/g, '');
        const phoneNumberLength = phoneNumber.length;
        if (phoneNumberLength < 4) return phoneNumber;
        if (phoneNumberLength < 8) {
            return `${phoneNumber.slice(0, 3)}-${phoneNumber.slice(3)}`;
        }
        return `${phoneNumber.slice(0, 3)}-${phoneNumber.slice(3, 7)}-${phoneNumber.slice(7, 11)}`;
    },

    handlePhoneInput(e) {
        const formattedValue = this.formatPhoneNumber(e.target.value);
        e.target.value = formattedValue;
    },

    templatesCache: {},

    async loadTemplate(name) {
        if (this.templatesCache[name]) return this.templatesCache[name];
        const response = await fetch(`/static/templates/${name}.html`);
        const html = await response.text();
        this.templatesCache[name] = html;
        return html;
    }
};
