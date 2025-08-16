// document.addEventListener("DOMContentLoaded", () => {
//     const weightBtns = document.querySelectorAll(".weight-btn");
//     const qtyInput = document.getElementById("quantity");
//     const decreaseBtn = document.getElementById("decrease");
//     const increaseBtn = document.getElementById("increase");
//     const addToCartBtn = document.getElementById("addToCart");
//     const cartCountEl = document.querySelector(".icon-btn[title='Cart'] span");

//     weightBtns.forEach(btn => {
//         btn.addEventListener("click", () => {
//             weightBtns.forEach(b => b.classList.remove("active"));
//             btn.classList.add("active");
//         });
//     });

//     decreaseBtn.addEventListener("click", () => {
//         let val = parseInt(qtyInput.value);
//         if (val > 1) qtyInput.value = val - 1;
//     });

//     increaseBtn.addEventListener("click", () => {
//         qtyInput.value = parseInt(qtyInput.value) + 1;
//     });

//     addToCartBtn.addEventListener("click", () => {
//         alert("Added to cart!");
//         let count = parseInt(cartCountEl?.textContent || "0") + 1;
//         if (cartCountEl) cartCountEl.textContent = count;
//     });
// });
// document.getElementById("addToCart").addEventListener("click", function () {
//     fetch(`/cart/add/${productId}/`) // productId should be passed in template
//         .then(res => res.json())
//         .then(data => {
//             if (data.success) {
//                 let cartCountEl = document.getElementById("cartCount");
//                 cartCountEl.textContent = data.cart_count;
//                 cartCountEl.classList.add("pop");
//                 setTimeout(() => cartCountEl.classList.remove("pop"), 300);
//             }
//         });
// });



document.addEventListener("DOMContentLoaded", () => {
  const weightBtns   = document.querySelectorAll(".weight-btn");
  const qtyInput     = document.getElementById("quantity");
  const decreaseBtn  = document.getElementById("decrease");
  const increaseBtn  = document.getElementById("increase");
  const addToCartBtn = document.getElementById("addToCart");
  const cartCountEl  = document.getElementById("cartCount");

  // optional: style toggle for weight buttons
  weightBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      weightBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });

  // Helpers
  const clampInt = (v, min=1) => {
    const n = parseInt(v, 10);
    return Number.isFinite(n) && n >= min ? n : min;
  };

  // Increase / Decrease the input value (local)
  decreaseBtn?.addEventListener("click", () => {
    qtyInput.value = String(Math.max(1, clampInt(qtyInput.value) - 1));
  });

  increaseBtn?.addEventListener("click", () => {
    qtyInput.value = String(clampInt(qtyInput.value) + 1);
  });

  // CSRF from cookie (Django docs)
  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return decodeURIComponent(parts.pop().split(";").shift());
  }
  const csrftoken = getCookie("csrftoken");

  // Add to cart using the current qty
  addToCartBtn.addEventListener("click", () => {
    const productId = addToCartBtn.dataset.productId;
    const qty = clampInt(qtyInput?.value || "1");

    // --- OPTION A: POST (recommended) ---
    const form = new FormData();
    form.append("qty", String(qty));

    fetch(`/cart/add/${productId}/`, {
      method: "POST",
      headers: { "X-CSRFToken": csrftoken },
      body: form
    })
      .then(r => {
        // if view has @login_required and user is not logged in,
        // Django may redirect. Follow it.
        if (r.redirected) {
          window.location.href = r.url;
          return Promise.reject();
        }
        return r.json();
      })
      .then(data => {
        if (data?.success && cartCountEl) {
          cartCountEl.textContent = data.cart_count;
          cartCountEl.classList.add("pop");
          setTimeout(() => cartCountEl.classList.remove("pop"), 300);
        }
      })
      .catch(() => {});

    // --- OPTION B: GET with ?qty= (if your view expects GET) ---
    // fetch(`/cart/add/${productId}/?qty=${encodeURIComponent(qty)}`)
    //   .then(res => res.json())
    //   .then(data => {
    //     if (data.success && cartCountEl) {
    //       cartCountEl.textContent = data.cart_count;
    //       cartCountEl.classList.add("pop");
    //       setTimeout(() => cartCountEl.classList.remove("pop"), 300);
    //     }
    //   })
    //   .catch(() => {});
  });
});
