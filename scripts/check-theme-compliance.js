const fs = require('fs');
const path = require('path');

const rootDir = path.resolve(__dirname, '..');
const cssFiles = [path.join(rootDir, 'src', 'css', 'main.css')];

const whiteTokens = new Set([
    'white',
    '#fff',
    '#ffffff',
    'rgb(255, 255, 255)',
    'rgba(255, 255, 255, 1)',
    'var(--light)',
    'var(--decol-white)'
]);

const lightApplyTokens = new Set(['text-white', 'text-light']);
const whiteBackgroundApplyTokens = new Set(['bg-white', 'bg-light']);

function stripComments(source) {
    return source.replace(/\/\*[\s\S]*?\*\//g, '');
}

function isWhiteValue(value) {
    const normalised = value.trim().toLowerCase();
    if (whiteTokens.has(normalised)) {
        return true;
    }
    return /^rgba?\(\s*255\s*,\s*255\s*,\s*255(?:\s*,\s*(?:1|1\.0))?\s*\)$/.test(normalised);
}

function selectorSpecificity(selector) {
    const cleaned = selector
        .replace(/:where\([^)]*\)/g, '')
        .replace(/:not\([^)]*\)/g, '')
        .replace(/::?[a-zA-Z-]+(?:\([^)]*\))?/g, '');
    const idCount = (cleaned.match(/#[\w-]+/g) || []).length;
    const classCount = (cleaned.match(/\.[\w-]+|\[[^\]]+\]/g) || []).length;
    const elementCount = cleaned
        .replace(/#[\w-]+/g, ' ')
        .replace(/\.[\w-]+/g, ' ')
        .replace(/\[[^\]]+\]/g, ' ')
        .split(/[\s>+~,]+/)
        .filter((part) => /^[a-zA-Z][\w-]*$/.test(part)).length;
    return idCount * 100 + classCount * 10 + elementCount;
}

function selectorCouldTargetButton(selector) {
    return /button|btn/.test(selector.toLowerCase());
}

function selectorCouldTargetButtonLink(selector) {
    const lowerSelector = selector.toLowerCase();
    return /(^|[\s>+~,.])a($|[\s>+~,.#:[])/.test(lowerSelector) && !selectorCouldTargetButton(lowerSelector);
}

function getDeclarations(body) {
    const declarations = [];
    const declarationPattern = /([a-zA-Z-]+)\s*:\s*([^;{}]+);/g;
    let match;
    while ((match = declarationPattern.exec(body))) {
        declarations.push({
            property: match[1].trim().toLowerCase(),
            value: match[2].trim()
        });
    }
    return declarations;
}

function getApplyTokens(body) {
    const tokens = [];
    const applyPattern = /@apply\s+([^;{}]+);/g;
    let match;
    while ((match = applyPattern.exec(body))) {
        tokens.push(...match[1].trim().split(/\s+/));
    }
    return tokens;
}

function scanCssFile(filePath) {
    const source = stripComments(fs.readFileSync(filePath, 'utf8'));
    const issues = [];
    const rules = [];
    const rulePattern = /([^{}@][^{}]*)\{([^{}]*)\}/g;
    let match;

    while ((match = rulePattern.exec(source))) {
        const selector = match[1].trim().replace(/\s+/g, ' ');
        const body = match[2];
        const declarations = getDeclarations(body);
        const applyTokens = getApplyTokens(body);

        const hasWhiteColor = declarations.some((decl) => decl.property === 'color' && isWhiteValue(decl.value));
        const hasWhiteBackground = declarations.some(
            (decl) => ['background', 'background-color'].includes(decl.property) && isWhiteValue(decl.value)
        );
        const hasApplyWhiteColor = applyTokens.some((token) => lightApplyTokens.has(token));
        const hasApplyWhiteBackground = applyTokens.some((token) => whiteBackgroundApplyTokens.has(token));

        const rule = {
            selector,
            body,
            declarations,
            applyTokens,
            index: rules.length,
            specificity: selectorSpecificity(selector),
            hasWhiteColor: hasWhiteColor || hasApplyWhiteColor,
            hasWhiteBackground: hasWhiteBackground || hasApplyWhiteBackground,
            hasNonWhiteColor: declarations.some((decl) => decl.property === 'color' && !isWhiteValue(decl.value)),
            hasApplyNonWhiteColor: applyTokens.some((token) => token.startsWith('text-') && !lightApplyTokens.has(token))
        };
        rules.push(rule);

        if (rule.hasWhiteColor && rule.hasWhiteBackground) {
            issues.push({
                filePath,
                selector,
                message: 'Rule defines both white foreground text and white background.'
            });
        }

        if (/button|btn/.test(selector.toLowerCase()) && rule.hasWhiteBackground) {
            const hasSafeTextOverride = rule.hasNonWhiteColor || rule.hasApplyNonWhiteColor;
            if (!hasSafeTextOverride) {
                issues.push({
                    filePath,
                    selector,
                    message: 'White button/background rule must explicitly set a non-white text color.'
                });
            }
        }
    }

    for (const buttonRule of rules.filter((rule) => selectorCouldTargetButton(rule.selector))) {
        const buttonColorDecl = buttonRule.declarations.find((decl) => decl.property === 'color');
        if (!buttonColorDecl) {
            continue;
        }

        const competingLinkRule = rules.find((rule) => {
            if (!selectorCouldTargetButtonLink(rule.selector)) {
                return false;
            }
            const competingColorDecl = rule.declarations.find((decl) => decl.property === 'color');
            if (!competingColorDecl) {
                return false;
            }
            const sameOrLaterWithSameSpecificity =
                rule.specificity === buttonRule.specificity && rule.index > buttonRule.index;
            return rule.specificity > buttonRule.specificity || sameOrLaterWithSameSpecificity;
        });

        if (competingLinkRule) {
            issues.push({
                filePath,
                selector: buttonRule.selector,
                message: `Button text color can be overridden by "${competingLinkRule.selector}". Increase button selector specificity or scope the link rule.`
            });
        }
    }

    return { issues, rules };
}

function main() {
    const allIssues = [];

    for (const filePath of cssFiles) {
        if (!fs.existsSync(filePath)) {
            allIssues.push({
                filePath,
                selector: '(file)',
                message: 'Expected theme CSS file does not exist.'
            });
            continue;
        }
        allIssues.push(...scanCssFile(filePath).issues);
    }

    if (allIssues.length > 0) {
        console.error('Theme compliance check failed:');
        for (const issue of allIssues) {
            console.error(`- ${path.relative(rootDir, issue.filePath)} :: ${issue.selector}`);
            console.error(`  ${issue.message}`);
        }
        process.exit(1);
    }

    console.log('Theme compliance check passed: no white-on-white or white-button text issues found.');
}

main();
