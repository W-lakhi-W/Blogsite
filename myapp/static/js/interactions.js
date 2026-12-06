document.addEventListener('DOMContentLoaded', () => {
  const notificationRegion = document.querySelector('[data-notification-region]');
  const scheduleNotificationDismissal = (notification) => {
    const timeoutId = window.setTimeout(() => notification.remove(), 6000);
    const dismissButton = notification.querySelector('[data-dismiss-notification]');
    if (dismissButton) {
      dismissButton.addEventListener('click', () => {
        window.clearTimeout(timeoutId);
        notification.remove();
      });
    }
  };
  const showNotification = (message, type = 'success') => {
    if (!notificationRegion) return;

    const notification = document.createElement('div');
    notification.className = `app-notification app-notification-${type}`;
    notification.setAttribute('role', type === 'error' ? 'alert' : 'status');

    const text = document.createElement('span');
    text.textContent = message;
    notification.appendChild(text);

    const dismissButton = document.createElement('button');
    dismissButton.type = 'button';
    dismissButton.className = 'notification-dismiss';
    dismissButton.setAttribute('aria-label', 'Dismiss notification');
    dismissButton.dataset.dismissNotification = '';
    const dismissIcon = document.createElement('i');
    dismissIcon.className = 'bi bi-x-lg';
    dismissIcon.setAttribute('aria-hidden', 'true');
    dismissButton.appendChild(dismissIcon);
    notification.appendChild(dismissButton);

    notificationRegion.appendChild(notification);
    scheduleNotificationDismissal(notification);
  };

  if (notificationRegion) {
    notificationRegion.querySelectorAll('[data-app-notification]').forEach(scheduleNotificationDismissal);
  }

  document.querySelectorAll('form[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  document.querySelectorAll('[data-hero-carousel]').forEach((carousel) => {
    const slides = Array.from(carousel.querySelectorAll('[data-hero-slide]'));
    const counter = carousel.querySelector('[data-carousel-index]');
    const previousButton = carousel.querySelector('[data-carousel-prev]');
    const nextButton = carousel.querySelector('[data-carousel-next]');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (slides.length < 2) return;

    let activeIndex = 0;
    let timerId;
    let isHovered = false;
    let hasFocus = false;

    const showSlide = (index) => {
      activeIndex = (index + slides.length) % slides.length;
      slides.forEach((slide, slideIndex) => {
        const isActive = slideIndex === activeIndex;
        slide.classList.toggle('is-active', isActive);
        slide.setAttribute('aria-hidden', String(!isActive));
      });
      if (counter) counter.textContent = String(activeIndex + 1).padStart(2, '0');
    };

    const stopTimer = () => {
      window.clearInterval(timerId);
      timerId = undefined;
    };

    const startTimer = () => {
      stopTimer();
      if (isHovered || hasFocus || document.hidden || reducedMotion.matches) return;
      timerId = window.setInterval(() => showSlide(activeIndex + 1), 5000);
    };

    if (previousButton) {
      previousButton.addEventListener('click', () => {
        showSlide(activeIndex - 1);
        startTimer();
      });
    }
    if (nextButton) {
      nextButton.addEventListener('click', () => {
        showSlide(activeIndex + 1);
        startTimer();
      });
    }
    carousel.addEventListener('pointerenter', () => {
      isHovered = true;
      stopTimer();
    });
    carousel.addEventListener('pointerleave', () => {
      isHovered = false;
      startTimer();
    });
    carousel.addEventListener('focusin', () => {
      hasFocus = true;
      stopTimer();
    });
    carousel.addEventListener('focusout', (event) => {
      if (!carousel.contains(event.relatedTarget)) {
        hasFocus = false;
        startTimer();
      }
    });
    document.addEventListener('visibilitychange', startTimer);
    if (reducedMotion.addEventListener) {
      reducedMotion.addEventListener('change', startTimer);
    } else {
      reducedMotion.addListener(startTimer);
    }
    startTimer();
  });

  document.querySelectorAll('[data-image-preview]').forEach((input) => {
    input.addEventListener('change', () => {
      const preview = document.querySelector(input.dataset.imagePreview);
      const uploadForm = input.closest('[data-profile-photo-form]');
      const saveButton = uploadForm && uploadForm.querySelector('[data-photo-submit]');
      const file = input.files && input.files[0];
      if (!file || !preview) {
        if (preview) {
          preview.removeAttribute('src');
          preview.classList.remove('is-visible');
        }
        if (saveButton) saveButton.hidden = true;
        return;
      }
      if (preview.dataset.objectUrl) URL.revokeObjectURL(preview.dataset.objectUrl);
      preview.dataset.objectUrl = URL.createObjectURL(file);
      preview.src = preview.dataset.objectUrl;
      preview.classList.add('is-visible');
      if (saveButton) saveButton.hidden = false;
    });
  });

  document.querySelectorAll('[data-photo-picker]').forEach((button) => {
    button.addEventListener('click', () => {
      const form = button.closest('[data-profile-photo-form]');
      const fileInput = form && form.querySelector('input[type="file"]');
      if (fileInput) fileInput.click();
    });
  });

  document.querySelectorAll('[data-like-form]').forEach((form) => {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const button = form.querySelector('button[type="submit"]');
      const count = form.querySelector('[data-like-count]');
      const icon = button.querySelector('.bi');
      const error = form.querySelector('[data-like-error]');
      button.disabled = true;
      error.textContent = '';

      try {
        const response = await fetch(form.action, {
          method: 'POST',
          body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
        });
        if (!response.ok) throw new Error('Unable to update this like.');
        const result = await response.json();
        count.textContent = result.total_likes;
        const isLiked = result.liked;
        button.setAttribute('aria-pressed', String(isLiked));
        button.setAttribute('aria-label', `${isLiked ? 'Unlike' : 'Like'} this story`);
        icon.classList.toggle('bi-heart-fill', isLiked);
        icon.classList.toggle('bi-heart', !isLiked);
        showNotification(result.message);
      } catch (requestError) {
        error.textContent = 'Could not update your like. Please try again.';
        showNotification(error.textContent, 'error');
      } finally {
        button.disabled = false;
      }
    });
  });

  document.querySelectorAll('[data-follow-form]').forEach((form) => {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const error = form.querySelector('[data-follow-error]');
      const relatedForms = document.querySelectorAll(`[data-follow-user="${form.dataset.followUser}"]`);
      const followerCounts = document.querySelectorAll(`[data-followers-count="${form.dataset.followUser}"]`);
      relatedForms.forEach((relatedForm) => {
        const relatedButton = relatedForm.querySelector('[data-follow-button]');
        if (relatedButton) relatedButton.disabled = true;
      });
      error.textContent = '';

      try {
        const response = await fetch(form.action, {
          method: 'POST',
          body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
        });
        if (!response.ok) throw new Error('Unable to update this follow.');
        const result = await response.json();
        const isFollowing = result.following;
        followerCounts.forEach((count) => {
          count.textContent = result.followers_count;
        });
        relatedForms.forEach((relatedForm) => {
          const button = relatedForm.querySelector('[data-follow-button]');
          if (!button) return;
          button.setAttribute('aria-pressed', String(isFollowing));
          button.classList.toggle('btn-primary', !isFollowing);
          button.classList.toggle('btn-quiet', isFollowing);
          button.innerHTML = isFollowing
            ? '<i class="bi bi-person-check me-2" aria-hidden="true"></i>Following'
            : '<i class="bi bi-person-plus me-2" aria-hidden="true"></i>Follow';
        });
        showNotification(result.message);
      } catch (requestError) {
        error.textContent = 'Could not update your follow. Please try again.';
        showNotification(error.textContent, 'error');
      } finally {
        relatedForms.forEach((relatedForm) => {
          const relatedButton = relatedForm.querySelector('[data-follow-button]');
          if (relatedButton) relatedButton.disabled = false;
        });
      }
    });
  });
});
