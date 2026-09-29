import Head from 'next/head';

const skills = [
    'Microsoft Excel',
    'Voluntary Sector',
    'Community Service',
    'Stakeholder Management',
    'SPSS',
    'Python',
    'Qualitative Research'
];

const highlights = [
    'Multilingual researcher and education professional with a PhD background in politics and social policy.',
    'Experienced in evidence review, stakeholder research, knowledge-base development, and inclusive education.',
    'Fluent in English and Mandarin Chinese, with intermediate Japanese and Enhanced DBS certification.'
];

const experience = [
    {
        organisation: 'Wykebeck Primary School',
        role: 'Teaching Assistant',
        dates: 'September 2025 - Present',
        location: 'Leeds',
        points: [
            'Supports Year 5 pupils through Teaching Personnel, including KS1, KS2, SEN, EAL, literacy, numeracy and phonics support.',
            'Adapts classroom support to different ability levels and provides one-to-one tutoring, behaviour support and emotional support.',
            'Works with teachers and support staff within safeguarding, school policy, code of practice and relationship-based support frameworks.'
        ]
    },
    {
        organisation: 'Refugee Council (Yorkshire)',
        role: 'Volunteer',
        dates: 'September 2024 - September 2025',
        location: 'York',
        points: [
            'Supported Creative Club sessions for children and families from refugee and migrant backgrounds in a migrant hotel setting.',
            'Helped design and run structured colouring and creative activities that created a safe, welcoming space for expression and confidence-building.',
            'Engaged with parents, carers, Refugee Council staff and charity volunteers to support participation and maintain an inclusive environment.'
        ]
    },
    {
        organisation: 'University of York',
        role: 'Research Assistant',
        dates: 'August 2023 - August 2025',
        location: 'York',
        points: [
            'Collected, processed and structured institutional documentation and qualitative research for a verified knowledge base used by an automated conversational system.',
            'Worked with confidential institutional and stakeholder evidence under GDPR and responsible data-use expectations.',
            'Conducted semi-structured interviews, analysed survey evidence, and used stakeholder feedback to inform system design and validation.',
            'Tested a responsive front-end interface and contributed to a website and chatbot focused on accessibility, usefulness and digital inclusion.'
        ]
    },
    {
        organisation: 'University of York',
        role: 'Research Assistant - CATE Project Support',
        dates: 'August 2023 - January 2024',
        location: 'York',
        points: [
            'Supported an institutional expression of interest for the Collaborative Award for Teaching Excellence under tight delivery windows.',
            'Conducted targeted literature reviews, gathered evidence from student evaluation data and institutional metrics, and planned primary data collection.',
            'Prepared ethics documentation and integrated quantitative administrative evidence with new qualitative insights for reporting.'
        ]
    },
    {
        organisation: 'School for Business and Society, University of York',
        role: 'Graduate Teaching Assistant',
        dates: 'February 2025 - June 2025',
        location: 'York',
        points: [
            'Facilitated undergraduate seminar discussions and guided students through core social science concepts.',
            'Taught data analysis fundamentals using Excel and quantitative and qualitative methodologies for real-world social policy issues.',
            'Marked essays, evaluated learning progress, provided developmental feedback and supported student engagement.'
        ]
    }
];

const education = [
    {
        institution: 'University of York',
        qualification: 'Doctor of Philosophy - PhD, Politics',
        dates: 'September 2020 - January 2026'
    },
    {
        institution: 'Waseda University',
        qualification: 'Visiting Research Student, Political Science',
        dates: 'July 2022 - July 2023'
    },
    {
        institution: 'Beijing Foreign Studies University',
        qualification: "Master's Degree, International Politics",
        dates: 'September 2017 - June 2020'
    },
    {
        institution: 'Niigata University',
        qualification: 'Academic Exchange Programme, East Asian Studies',
        dates: 'April 2018 - March 2019'
    },
    {
        institution: 'Yanshan University',
        qualification: "Bachelor's Degree, International Politics",
        dates: 'September 2013 - June 2017'
    }
];

const publications = [
    {
        citation:
            'Compton, T. and Huang, G. (2026) "The allure of self-help: Trade unions, moralism, and the legacy of Samuel Smiles."',
        journal: 'Capital & Class, OnlineFirst. First published online 6 July 2026.',
        doi: 'https://doi.org/10.1177/03098168261459864'
    }
];

export default function CvPage() {
    return (
        <div className="decol-page cv-page">
            <Head>
                <title>Ge Huang CV | SBS Decolonisation Project</title>
                <meta
                    name="description"
                    content="A parsed CV profile for Ge Huang, researcher and education professional."
                />
            </Head>

            <header className="decol-hero cv-hero">
                <div className="decol-container cv-hero-grid">
                    <div>
                        <p className="decol-kicker">Profile</p>
                        <h1>Ge Huang</h1>
                        <p className="cv-role">Researcher, education professional and community engagement practitioner</p>
                    </div>
                    <address className="cv-contact-card">
                        <a href="mailto:gehuang1777@163.com">gehuang1777@163.com</a>
                        <span>Leeds, England, United Kingdom</span>
                        <a href="https://www.linkedin.com/in/ge-huang-4732b3237">LinkedIn profile</a>
                    </address>
                </div>
            </header>

            <main className="decol-container decol-main">
                <section className="cv-intro">
                    <div>
                        <h2>Professional Summary</h2>
                        <p>
                            Ge Huang is a multilingual researcher and education professional with a robust background in
                            social policy, academic inquiry and community-facing engagement. Her doctoral research at
                            the University of York examines complex integration and cultural experiences, translating
                            qualitative data and social research into actionable insights.
                        </p>
                        <p>
                            She brings hands-on experience from schools, higher education and voluntary-sector settings,
                            with strengths in inclusive learning, stakeholder engagement, research coordination and
                            evidence-based programme development.
                        </p>
                    </div>
                    <aside className="decol-card cv-snapshot">
                        <h3>Core Strengths</h3>
                        <ul>
                            {highlights.map((highlight) => (
                                <li key={highlight}>{highlight}</li>
                            ))}
                        </ul>
                    </aside>
                </section>

                <section>
                    <h2>Skills</h2>
                    <div className="cv-pill-list">
                        {skills.map((skill) => (
                            <span key={skill}>{skill}</span>
                        ))}
                    </div>
                </section>

                <section>
                    <h2>Experience</h2>
                    <div className="cv-timeline">
                        {experience.map((item) => (
                            <article className="decol-card cv-role-card" key={`${item.organisation}-${item.role}`}>
                                <div className="cv-role-heading">
                                    <div>
                                        <h3>{item.role}</h3>
                                        <p>{item.organisation}</p>
                                    </div>
                                    <div className="cv-meta">
                                        <span>{item.dates}</span>
                                        <span>{item.location}</span>
                                    </div>
                                </div>
                                <ul>
                                    {item.points.map((point) => (
                                        <li key={point}>{point}</li>
                                    ))}
                                </ul>
                            </article>
                        ))}
                    </div>
                </section>

                <section>
                    <h2>Education</h2>
                    <div className="cv-education-grid">
                        {education.map((item) => (
                            <article className="decol-card cv-education-card" key={`${item.institution}-${item.dates}`}>
                                <h3>{item.institution}</h3>
                                <p>{item.qualification}</p>
                                <span>{item.dates}</span>
                            </article>
                        ))}
                    </div>
                </section>

                <section>
                    <h2>Publications</h2>
                    <div className="cv-publication-list">
                        {publications.map((item) => (
                            <article className="decol-card cv-publication-card" key={item.doi}>
                                <h3>{item.citation}</h3>
                                <p>{item.journal}</p>
                                <a href={item.doi}>{item.doi}</a>
                            </article>
                        ))}
                    </div>
                </section>

                <div className="cv-actions">
                    <a className="decol-btn" href="/">
                        Back to project
                    </a>
                </div>
            </main>
        </div>
    );
}
