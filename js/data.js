/*
 * Global Supplements Academy — site settings and brands
 * ------------------------------------------------------------
 * Course content is NOT edited here. It lives in the Excel workbooks in
 * content/courses/ and is converted into js/courses.js by
 * tools/build_content.py. See docs/content-guide.md.
 */

window.ACADEMY = {
  settings: {
    /*
     * Prize draw promoted on the certificate request page. Set enabled to
     * false to hide it everywhere, or remove a brand's entry to hide it for
     * that brand. termsUrl should point to the published terms and
     * conditions; while it is empty the page says terms are available on request.
     */
    prizeDraw: {
      enabled: true,
      termsUrl: "",
      brands: {
        naf: {
          title: "Win £100 and some NAF goodies",
          text: "Request your certificate for a chance to win £100 and some NAF goodies in our quarterly prize draw. Every certificate you request is a new entry.",
        },
        nvc: {
          title: "Win £100 and some NVC goodies",
          text: "Request your certificate for a chance to win £100 and some NVC goodies in our quarterly prize draw. Every certificate you request is a new entry.",
        },
        nutrilabs: {
          title: "Win £100 and some NutriLabs goodies",
          text: "Request your certificate for a chance to win £100 and some NutriLabs goodies in our quarterly prize draw. Every certificate you request is a new entry.",
        },
      },
    },
    /*
     * Pre-filled Microsoft Forms link for certificate requests.
     * See docs/certificate-setup.md. When creating the pre-filled link in
     * Microsoft Forms, type these placeholders as the answers and the site
     * swaps in the learner's real details:
     *   __COURSE__  __BRAND__  __SCORE__  __DATE__  __CERTID__
     * Leave empty to run in demo mode.
     */
    certificateFormUrl:
      "https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=q1o_0F9d8UqWdOW6pZzwDw8Zv4HuLRNHn3KgATwpbrtURDExNzczWDMwMTAzVlVMOEZVVUo0MFFEUS4u&r3281a4505a6441bf89fb79ccc89fb123=__COURSE__&r4259febeed0d48ea97678f445e30a274=__BRAND__&r2bbe440eb8de41519b3a984fc341a25d=__SCORE__&r32b8711d00054c6eb8d2e5c1deac7e67=__DATE__&refad225f2624421d97ac00fc6d8e8f8b=__CERTID__",
  },

  brands: {
    naf: {
      id: "naf",
      name: "NAF",
      fullName: "NAF Equine",
      logo: "assets/logos/naf-logo.png",
      logoOnDark: true,
      species: "Horses",
      tagline: "Five Star nutrition for every horse",
      intro:
        "Learn the science behind NAF's Five Star supplements — from joint care and digestion to performance and the everyday needs of the horse.",
      site: "https://nafequine.com/",
    },
    nvc: {
      id: "nvc",
      name: "NVC",
      fullName: "Natural VetCare",
      logo: "assets/logos/nvc-logo.png",
      logoOnDark: false,
      species: "Dogs",
      tagline: "For waggier tails",
      intro:
        "Vet-approved, all-natural daily care for dogs. Get to know the range that keeps tums happy, joints moving and tails wagging.",
      site: "https://naturalvetcare.co.uk/",
    },
    nutrilabs: {
      id: "nutrilabs",
      name: "Nutrilabs",
      fullName: "NutriLabs",
      logo: "assets/logos/nutrilabs-logo-white.png",
      logoOnDark: true,
      species: "Dogs, cats & horses",
      tagline: "High-quality feed supplements, developed with vets",
      intro:
        "Clinically-minded supplements for veterinary practice. Build confidence recommending NutriLabs products for gastric, joint and respiratory support.",
      site: "https://nutrilabs.eu/en/",
    },
  },

  // Courses are generated from the Excel workbooks in content/courses/
  // by tools/build_content.py and loaded from js/courses.js.
  courses: [],
};
