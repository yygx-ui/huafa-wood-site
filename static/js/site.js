const header = document.querySelector("[data-header]");
const menuToggle = document.querySelector("[data-menu-toggle]");
const mobileMenu = document.querySelector("[data-mobile-menu]");
const lightboxDialog = document.querySelector("[data-lightbox-dialog]");
const inquiryForm = document.querySelector(".inquiry-form");

function setMenu(open) {
    if (!menuToggle || !mobileMenu) return;
    menuToggle.setAttribute("aria-expanded", String(open));
    mobileMenu.setAttribute("aria-hidden", String(!open));
    mobileMenu.classList.toggle("is-open", open);
    document.body.classList.toggle("menu-open", open);
}

menuToggle?.addEventListener("click", () => {
    setMenu(menuToggle.getAttribute("aria-expanded") !== "true");
});

mobileMenu?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => setMenu(false));
});

window.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && mobileMenu?.classList.contains("is-open")) {
        setMenu(false);
    }
});

const updateHeader = () => {
    header?.classList.toggle("is-scrolled", window.scrollY > 32);
};
updateHeader();
window.addEventListener("scroll", updateHeader, { passive: true });

const revealItems = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            });
        },
        { threshold: 0.08, rootMargin: "0px 0px -5% 0px" }
    );
    revealItems.forEach((item) => observer.observe(item));
} else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
}

document.querySelectorAll("[data-lightbox]").forEach((trigger) => {
    trigger.addEventListener("click", () => {
        if (!lightboxDialog) return;
        lightboxDialog.querySelector("[data-lightbox-image]").src =
            trigger.dataset.lightboxImageSrc;
        lightboxDialog.querySelector("[data-lightbox-image]").alt =
            trigger.dataset.lightboxTitle || "";
        lightboxDialog.querySelector("[data-lightbox-title]").textContent =
            trigger.dataset.lightboxTitle || "";
        lightboxDialog.querySelector("[data-lightbox-kicker]").textContent =
            trigger.dataset.lightboxKicker || "";
        lightboxDialog.querySelector("[data-lightbox-caption]").textContent =
            trigger.dataset.lightboxCaption || "";
        lightboxDialog.showModal();
        document.body.classList.add("dialog-open");
    });
});

lightboxDialog
    ?.querySelector("[data-lightbox-close]")
    .addEventListener("click", () => lightboxDialog.close());

lightboxDialog?.addEventListener("click", (event) => {
    if (event.target === lightboxDialog) lightboxDialog.close();
});

lightboxDialog?.addEventListener("close", () => {
    document.body.classList.remove("dialog-open");
});

const gallery = document.querySelector("[data-gallery]");
if (gallery) {
    const items = [...gallery.querySelectorAll("[data-gallery-item]")];
    const buttons = [...gallery.querySelectorAll("[data-filter]")];
    const search = gallery.querySelector("[data-gallery-search]");
    const count = gallery.querySelector("[data-gallery-count]");
    const empty = gallery.querySelector("[data-gallery-empty]");
    let activeFilter = "all";

    const applyFilter = () => {
        const query = (search?.value || "").trim().toLocaleLowerCase();
        let visible = 0;
        items.forEach((item) => {
            const categoryMatch =
                activeFilter === "all" || item.dataset.category === activeFilter;
            const searchMatch = !query || item.dataset.search.includes(query);
            const show = categoryMatch && searchMatch;
            item.hidden = !show;
            if (show) visible += 1;
        });
        if (count) count.textContent = String(visible);
        if (empty) empty.hidden = visible !== 0;
    };

    buttons.forEach((button) => {
        button.addEventListener("click", () => {
            activeFilter = button.dataset.filter;
            buttons.forEach((item) => item.classList.toggle("is-active", item === button));
            applyFilter();
        });
    });
    search?.addEventListener("input", applyFilter);
}

if (document.body.dataset.static === "true" && inquiryForm) {
    inquiryForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const values = new FormData(inquiryForm);
        const language = document.documentElement.lang;
        const lines =
            language === "zh-CN"
                ? [
                      "华木实业项目询价",
                      `称呼：${values.get("name") || ""}`,
                      `公司 / 项目：${values.get("company") || ""}`,
                      `联系方式：${values.get("contact_info") || ""}`,
                      `感兴趣的产品：${values.get("product") || ""}`,
                      `项目需求：${values.get("message") || ""}`,
                  ]
                : [
                      "HUAMU INDUSTRIAL project enquiry",
                      `Name: ${values.get("name") || ""}`,
                      `Company / project: ${values.get("company") || ""}`,
                      `Contact: ${values.get("contact_info") || ""}`,
                      `Product of interest: ${values.get("product") || ""}`,
                      `Project requirements: ${values.get("message") || ""}`,
                  ];
        const whatsapp = document.body.dataset.whatsapp;
        window.location.href = `${whatsapp}?text=${encodeURIComponent(lines.join("\n"))}`;
    });
}
