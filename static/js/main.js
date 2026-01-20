let lastScrollY = window.scrollY;
window.addEventListener("scroll", () => {
    const scrollPosition = window.scrollY;
    const stickyHeader = document.querySelector("#header");
    if (window.scrollY > 200) {
        if (scrollPosition < lastScrollY) {
            stickyHeader.classList.add("sticky-header");
        }
        else {
            stickyHeader.classList.remove("sticky-header");
        }
        lastScrollY = scrollPosition;
    }
    else {
        stickyHeader.classList.remove("sticky-header");
    }
});


let swiper = new Swiper('.swiper', {
    // Optional parameters
    loop: true,
    spaceBetween: 32,
    grabCursor: true,
  
    // If we need pagination
    pagination: {
        el: '.swiper-pagination',
        clickable: true,
        dynamicBullets: true,
    },
  
    // Navigation arrows
    navigation: {
      nextEl: '.swiper-button-next',
      prevEl: '.swiper-button-prev',
    },

    // Breakpoints
    breakpoints: {
        600: {
            slidesPerView: 2,
        },
        1000: {
            slidesPerView: 5,
        }
    },

    offset: false
  
});
  