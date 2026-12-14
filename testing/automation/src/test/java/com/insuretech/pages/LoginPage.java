package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class LoginPage extends BasePage {
    private static final By USERNAME_INPUT = By.id("login-username");
    private static final By PASSWORD_INPUT = By.id("login-password");
    private static final By SUBMIT_BTN = By.cssSelector("button[type='submit']");
    private static final By ERROR_ALERT = By.cssSelector(".alert-error");

    public LoginPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/login");
    }

    public void login(String username, String password) {
        type(USERNAME_INPUT, username);
        type(PASSWORD_INPUT, password);
        click(SUBMIT_BTN);
    }

    public String getErrorMessage() {
        return waitVisible(ERROR_ALERT).getText();
    }
}
