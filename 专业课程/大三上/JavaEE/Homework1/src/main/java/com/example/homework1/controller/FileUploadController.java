package com.example.homework1.controller;

import com.example.homework1.service.MinioService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

@Controller
public class FileUploadController {

    @Autowired
    private MinioService minioService;

    @GetMapping("/")
    public String uploadPage() {
        return "upload";
    }

    @PostMapping("/upload")
    public String handleFileUpload(@RequestParam("file") MultipartFile file,
                                  @RequestParam("groupName") String groupName,
                                  RedirectAttributes redirectAttributes) {
        if (file.isEmpty()) {
            redirectAttributes.addFlashAttribute("message", "请选择一个文件！");
            return "redirect:/";
        }

        if (groupName == null || groupName.trim().isEmpty()) {
            redirectAttributes.addFlashAttribute("message", "请输入组号！");
            return "redirect:/";
        }

        try {
            String fileName = minioService.uploadFile(file, groupName.trim());
            String fileUrl = minioService.getFileUrl(fileName);
            
            redirectAttributes.addFlashAttribute("message", 
                "文件上传成功！文件名: " + fileName);
            redirectAttributes.addFlashAttribute("fileUrl", fileUrl);
            redirectAttributes.addFlashAttribute("success", true);
        } catch (Exception e) {
            redirectAttributes.addFlashAttribute("message", 
                "文件上传失败: " + e.getMessage());
            redirectAttributes.addFlashAttribute("success", false);
        }

        return "redirect:/";
    }
}