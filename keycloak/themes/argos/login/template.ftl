<#-- Layout ARGOS; mantém as seções e o contexto dos templates nativos do Keycloak. -->
<#import "footer.ftl" as loginFooter>
<#macro registrationLayout bodyClass="" displayInfo=false displayMessage=true displayRequiredFields=false>
<!DOCTYPE html>
<html lang="${(locale.currentLanguageTag)!'pt-BR'}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex, nofollow">
    <title>${msg("argosPageTitle")}</title>
    <link rel="icon" type="image/svg+xml" href="${url.resourcesPath}/img/argos-login-icon.svg">
    <#if properties.stylesCommon?has_content>
        <#list properties.stylesCommon?split(' ') as style>
            <link href="${url.resourcesCommonPath}/${style}" rel="stylesheet">
        </#list>
    </#if>
    <#if properties.styles?has_content>
        <#list properties.styles?split(' ') as style>
            <link href="${url.resourcesPath}/${style}" rel="stylesheet">
        </#list>
    </#if>
    <#if properties.scripts?has_content>
        <#list properties.scripts?split(' ') as script>
            <script src="${url.resourcesPath}/${script}" defer></script>
        </#list>
    </#if>
    <#-- Dependências usadas pelos templates nativos (WebAuthn e ações de autenticação). -->
    <script type="importmap">{"imports":{"rfc4648":"${url.resourcesCommonPath}/vendor/rfc4648/rfc4648.js"}}</script>
    <#if scripts??>
        <#list scripts as script><script src="${script}"></script></#list>
    </#if>
    <script type="module">
        import { startSessionPolling } from "${url.resourcesPath}/js/authChecker.js";
        startSessionPolling("${url.ssoLoginInOtherTabsUrl?no_esc}");
    </script>
</head>
<body class="argos-login ${bodyClass}">
<main class="login-layout">
    <section class="login-intro" aria-label="${msg('argosAbout')}">
        <img class="login-brand" src="${url.resourcesPath}/img/argos.svg" alt="ARGOS" width="480" height="128">
        <div class="login-intro-copy">
            <p>${msg("argosTagline")}</p>
            <p>${msg("argosDescription")}</p>
        </div>
        <p class="login-caption">${msg("argosCaption")}</p>
    </section>
    <section class="login-panel" aria-labelledby="kc-page-title">
        <div class="login-content">
            <img class="login-symbol" src="${url.resourcesPath}/img/argos-login-icon.svg" width="64" height="64" alt="">
            <header>
                <h1 id="kc-page-title"><#nested "header"></h1>
                <#if displayRequiredFields>
                    <p class="login-required"><span aria-hidden="true">*</span> ${msg("requiredFields")}</p>
                </#if>
                <#if auth?has_content && auth.showUsername() && !auth.showResetCredentials()>
                    <#nested "show-username">
                    <div id="kc-username">
                        <span id="kc-attempted-username">${auth.attemptedUsername}</span>
                        <a id="reset-login" href="${url.loginRestartFlowUrl}">${msg("restartLoginTooltip")}</a>
                    </div>
                </#if>
            </header>
            <div id="kc-content">
                <div id="kc-content-wrapper">
                    <#if displayMessage && message?has_content && (message.type != 'warning' || !isAppInitiatedAction??)>
                        <div class="login-message alert-${message.type}" role="<#if message.type == 'error'>alert<#else>status</#if>">
                            ${kcSanitize(message.summary)?no_esc}
                        </div>
                    </#if>
                    <#nested "form">
                    <#if auth?has_content && auth.showTryAnotherWayLink()>
                        <form id="kc-select-try-another-way-form" action="${url.loginAction}" method="post">
                            <button class="login-link" type="submit" name="tryAnotherWay" value="on">${msg("doTryAnotherWay")}</button>
                        </form>
                    </#if>
                    <#nested "socialProviders">
                    <#if displayInfo><div id="kc-info"><#nested "info"></div></#if>
                </div>
            </div>
            <@loginFooter.content/>
        </div>
    </section>
</main>
</body>
</html>
</#macro>
