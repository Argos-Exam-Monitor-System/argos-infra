<#import "template.ftl" as layout>
<#assign allowLocal = (realm.name == 'argos-dev' || realm.name == 'argos') && realm.password>
<#assign hasLoginError = messagesPerField.existsError('username', 'password')>
<@layout.registrationLayout displayMessage=!hasLoginError; section>
    <#if section == "header">
        ${msg("argosSignIn")}
    <#elseif section == "form">
        <div id="argos-login" data-local-open="${(hasLoginError || usernameHidden?? || (login.username!'')?has_content)?c}">
            <p class="login-subtitle">${msg("argosWelcome")}</p>
            <div id="institutional-login">
                <#assign hasSuap = false>
                <#if social.providers??>
                    <#list social.providers as provider>
                        <#if provider.alias == 'suap'>
                            <#assign hasSuap = true>
                            <a class="login-action" id="social-suap" href="${provider.loginUrl}">
                                ${msg("argosSuap")}<span aria-hidden="true">↗</span>
                            </a>
                        </#if>
                    </#list>
                </#if>
                <#if !hasSuap>
                    <button class="login-action" type="button" disabled>${msg("argosSuap")}</button>
                    <p class="login-helper" role="status">${msg("argosSuapUnavailable")}</p>
                </#if>
                <#if allowLocal>
                    <a class="login-link login-alternative" id="show-local-login" href="#local-login" aria-controls="local-login" aria-expanded="true">${msg("argosLocal")}</a>
                </#if>
            </div>
            <#if allowLocal>
                <div id="local-login">
                    <form id="kc-form-login" action="${url.loginAction}" method="post">
                        <#if !usernameHidden??>
                            <div class="login-field">
                                <label for="username">${msg("email")}</label>
                                <input id="username" name="username" type="text" inputmode="email" value="${(login.username!'')}" autocomplete="username" required
                                    aria-invalid="${hasLoginError?c}"<#if hasLoginError> aria-describedby="input-error"</#if>>
                            </div>
                        </#if>
                        <div class="login-field">
                            <label for="password">${msg("password")}</label>
                            <input id="password" name="password" type="password" autocomplete="current-password" required
                                aria-invalid="${hasLoginError?c}"<#if hasLoginError> aria-describedby="input-error"</#if>>
                        </div>
                        <#if hasLoginError>
                            <p id="input-error" class="login-message alert-error" role="alert">${kcSanitize(messagesPerField.getFirstError('username', 'password'))?no_esc}</p>
                        </#if>
                        <div class="login-options">
                            <#if realm.rememberMe && !usernameHidden??>
                                <label class="login-remember" for="rememberMe"><input id="rememberMe" name="rememberMe" type="checkbox"<#if login.rememberMe??> checked</#if>> ${msg("rememberMe")}</label>
                            </#if>
                            <#if realm.resetPasswordAllowed>
                                <a href="${url.loginResetCredentialsUrl}">${msg("doForgotPassword")}</a>
                            </#if>
                        </div>
                        <input type="hidden" name="credentialId"<#if auth.selectedCredential?has_content> value="${auth.selectedCredential}"</#if>>
                        <button class="login-action" id="kc-login" name="login" type="submit">${msg("argosSignIn")}</button>
                    </form>
                    <a class="login-link login-alternative" id="show-institutional-login" href="#institutional-login" hidden>${msg("argosBack")}</a>
                </div>
            </#if>
            <p class="login-helper login-privacy">${msg("argosPrivacy")}</p>
        </div>
    </#if>
</@layout.registrationLayout>
