package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class RegisterPage extends BasePage {
    public RegisterPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/register");
    }

    public void registerCustomer(
            String firstName,
            String lastName,
            String username,
            String email,
            String password,
            String confirmPassword) {
        type(By.id("reg-fn"), firstName);
        type(By.id("reg-ln"), lastName);
        type(By.id("reg-user"), username);
        type(By.id("reg-email"), email);
        type(By.id("reg-pw"), password);
        type(By.id("reg-cpw"), confirmPassword);
        click(By.cssSelector("button[type='submit']"));
    }

    public String getErrorMessage() {
        return waitVisible(By.cssSelector(".alert-error")).getText();
    }
}
